import os
import secrets
from datetime import date, datetime
from supabase import create_client, Client

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "Supabase is not configured. Create a .env file with "
        "SUPABASE_URL and SUPABASE_KEY."
    )

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------

def init_database():
    return True


def _rows(response):
    return response.data or []


def _first(response):
    rows = _rows(response)
    return rows[0] if rows else None


# -------------------------------------------------------------------
# Authentication / profiles
# -------------------------------------------------------------------

def generate_user_id():
    return "AP" + str(secrets.randbelow(900000) + 100000)


def _new_user_id():
    for _ in range(20):
        uid = generate_user_id()
        exists = _first(
            supabase.table("profiles")
            .select("id")
            .eq("user_id", uid)
            .limit(1)
            .execute()
        )
        if not exists:
            return uid
    raise RuntimeError("Could not generate a unique PrepArena ID.")


def _ensure_profile(auth_user):
    metadata = auth_user.user_metadata or {}
    profile = _first(
        supabase.table("profiles")
        .select("*")
        .eq("id", auth_user.id)
        .limit(1)
        .execute()
    )

    if profile:
        if metadata.get("avatar"):
            profile["avatar"] = metadata["avatar"]
        return profile

    name = (metadata.get("name") or auth_user.email or "Student").strip()
    username = (
        metadata.get("username")
        or (auth_user.email or "student").split("@")[0]
    ).strip()
    user_id = metadata.get("user_id") or _new_user_id()

    profile = {
        "id": auth_user.id,
        "user_id": user_id,
        "name": name,
        "username": username,
        "email": auth_user.email,
    }

    result = supabase.table("profiles").insert(profile).execute()
    saved = _first(result) or profile
    if metadata.get("avatar"):
        saved["avatar"] = metadata["avatar"]
    return saved


def create_user(name, username, email, password):
    name = name.strip()
    username = username.strip()
    email = email.strip().lower()

    try:
        existing = _first(
            supabase.table("profiles")
            .select("id")
            .eq("username", username)
            .limit(1)
            .execute()
        )
        if existing:
            return False, "Username already exists."

        initials = "".join(p[0].upper() for p in name.split()[:2]) or "ST"

        response = supabase.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        "name": name,
                        "username": username,
                        "user_id": _new_user_id(),
                        "avatar": initials,
                    }
                },
            }
        )

        auth_user = response.user
        if not auth_user:
            return False, "Account could not be created."

        if response.session:
            profile = _ensure_profile(auth_user)
            return True, profile["user_id"]

        return True, "CHECK_EMAIL"

    except Exception as e:
        msg = str(e)
        if "already registered" in msg.lower() or "already exists" in msg.lower():
            return False, "Email already registered."
        if "duplicate key" in msg.lower() and "username" in msg.lower():
            return False, "Username already exists."
        return False, msg


def _email_for_login(login):
    login = login.strip()

    if "@" in login:
        return login.lower()

    profile = _first(
        supabase.table("profiles")
        .select("email")
        .eq("username", login)
        .limit(1)
        .execute()
    )

    if not profile:
        profile = _first(
            supabase.table("profiles")
            .select("email")
            .eq("user_id", login.upper())
            .limit(1)
            .execute()
        )

    return profile.get("email") if profile else None


def login_user(login, password):
    email = _email_for_login(login)

    if not email:
        return None

    try:
        response = supabase.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
        auth_user = response.user

        if not auth_user:
            return None

        profile = _ensure_profile(auth_user)
        update_streak(profile["id"])
        full_user = get_user(profile["id"])
        if full_user and profile.get("avatar"):
            full_user["avatar"] = profile["avatar"]
        return full_user

    except Exception:
        return None


def update_profile_info(uid, new_name, new_avatar):
    try:
        clean_name = new_name.strip()
        if clean_name:
            supabase.table("profiles").update({"name": clean_name}).eq("id", uid).execute()
        supabase.auth.update_user(
            {"data": {"name": clean_name, "avatar": new_avatar}}
        )
        return True, "Profile updated."
    except Exception as e:
        return False, str(e)


def change_user_password(email, current_password, new_password):
    try:
        verify = supabase.auth.sign_in_with_password(
            {"email": email, "password": current_password}
        )
        if not verify.user:
            return False, "Current password is incorrect."
        supabase.auth.update_user({"password": new_password})
        return True, "Password updated successfully."
    except Exception as e:
        msg = str(e)
        if "invalid login" in msg.lower():
            return False, "Current password is incorrect."
        return False, msg


def get_user(uid):
    return _first(
        supabase.table("profiles")
        .select("*")
        .eq("id", uid)
        .limit(1)
        .execute()
    )


def update_streak(uid):
    user = get_user(uid)

    if not user:
        return

    today = date.today()
    streak = int(user.get("streak") or 0)
    last = user.get("last_active")

    if last:
        try:
            if isinstance(last, str):
                last_date = date.fromisoformat(last[:10])
            else:
                last_date = last

            diff = (today - last_date).days

            if diff == 1:
                streak += 1
            elif diff > 1:
                streak = 1

        except Exception:
            streak = max(1, streak)
    else:
        streak = 1

    supabase.table("profiles").update(
        {
            "streak": streak,
            "last_active": today.isoformat(),
        }
    ).eq("id", uid).execute()


# -------------------------------------------------------------------
# XP / level / badges
# -------------------------------------------------------------------

def level_from_xp(xp):
    xp = max(0, int(xp or 0))
    return xp // 500 + 1


def add_xp(uid, amount):
    user = get_user(uid)

    if not user:
        return 0, 1

    amount = max(0, int(amount))
    old_xp = int(user.get("xp") or 0)
    xp = old_xp + amount
    level = level_from_xp(xp)

    supabase.table("profiles").update(
        {
            "xp": xp,
            "level": level,
        }
    ).eq("id", uid).execute()

    check_badges(uid)
    return xp, level


def calculate_attempt_xp(score, total, base_xp=50):
    total = max(1, int(total))
    score = max(0, min(int(score), total))
    ratio = score / total

    completion = 10
    performance = round(base_xp * ratio)
    return max(completion, completion + performance)


# -------------------------------------------------------------------
# Attempts
# -------------------------------------------------------------------

def record_attempt(uid, module, topic, score, total, xp):
    supabase.table("attempts").insert(
        {
            "user_id": uid,
            "module": module,
            "topic": topic,
            "score": float(score),
            "total": float(total),
            "xp_earned": int(xp),
        }
    ).execute()

    user = get_user(uid)

    if user:
        supabase.table("profiles").update(
            {
                "questions_solved": int(user.get("questions_solved") or 0)
                + int(total),
                "tests_completed": int(user.get("tests_completed") or 0) + 1,
            }
        ).eq("id", uid).execute()

    return add_xp(uid, xp)


def record_aptitude(
    uid,
    section,
    difficulty,
    score,
    total,
    time_taken_seconds,
    xp,
):
    supabase.table("aptitude_attempts").insert(
        {
            "user_id": uid,
            "category": section,
            "difficulty": difficulty,
            "score": float(score),
            "total": float(total),
            "time_taken_seconds": int(time_taken_seconds),
        }
    ).execute()

    return record_attempt(
        uid,
        "Aptitude",
        section,
        score,
        total,
        xp,
    )


def record_interview(uid, interview_type, score, feedback, xp):
    supabase.table("interview_attempts").insert(
        {
            "user_id": uid,
            "interview_type": interview_type,
            "score": float(score),
            "feedback": feedback[:10000] if feedback else "",
        }
    ).execute()

    user = get_user(uid)

    if user:
        supabase.table("profiles").update(
            {
                "interview_completed": int(
                    user.get("interview_completed") or 0
                )
                + 1
            }
        ).eq("id", uid).execute()

    return add_xp(uid, xp)


def record_challenge(uid, challenge_date, score, total, xp):
    supabase.table("challenge_attempts").insert(
        {
            "user_id": uid,
            "challenge_date": str(challenge_date),
            "score": float(score),
            "total": float(total),
            "xp_earned": int(xp),
        }
    ).execute()

    return record_attempt(
        uid,
        "Daily Challenge",
        "Mixed CSE",
        score,
        total,
        xp,
    )


def get_attempts(uid, limit=30):
    return _rows(
        supabase.table("attempts")
        .select("*")
        .eq("user_id", uid)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )


# -------------------------------------------------------------------
# Dashboard statistics
# -------------------------------------------------------------------

def get_dashboard_stats(uid):
    user = get_user(uid)

    if not user:
        return {
            "xp": 0,
            "level": 1,
            "streak": 0,
            "questions_solved": 0,
            "tests_completed": 0,
            "interview_completed": 0,
            "average_score": 0.0,
            "total_attempts": 0,
            "recent_attempts": [],
        }

    attempts = get_attempts(uid, 100)

    total_questions = sum(float(a.get("total") or 0) for a in attempts)
    total_score = sum(float(a.get("score") or 0) for a in attempts)

    average_score = (
        (total_score / total_questions) * 100
        if total_questions > 0
        else 0.0
    )

    return {
        "xp": int(user.get("xp") or 0),
        "level": int(user.get("level") or level_from_xp(user.get("xp"))),
        "streak": int(user.get("streak") or 0),
        "questions_solved": int(user.get("questions_solved") or 0),
        "tests_completed": int(user.get("tests_completed") or 0),
        "interview_completed": int(user.get("interview_completed") or 0),
        "average_score": round(average_score, 1),
        "total_attempts": len(attempts),
        "recent_attempts": attempts[:10],
    }


# -------------------------------------------------------------------
# Learning progress
# -------------------------------------------------------------------

def get_progress(uid):
    rows = _rows(
        supabase.table("progress")
        .select("subject,progress")
        .eq("user_id", uid)
        .execute()
    )
    return {r["subject"]: r["progress"] for r in rows}


def update_progress(uid, subject, amount=5):
    current = _first(
        supabase.table("progress")
        .select("progress")
        .eq("user_id", uid)
        .eq("subject", subject)
        .limit(1)
        .execute()
    )

    value = min(
        100,
        (float(current["progress"]) if current else 0) + float(amount),
    )

    if current:
        supabase.table("progress").update(
            {"progress": value}
        ).eq("user_id", uid).eq("subject", subject).execute()
    else:
        supabase.table("progress").insert(
            {
                "user_id": uid,
                "subject": subject,
                "progress": value,
            }
        ).execute()

    return value


# -------------------------------------------------------------------
# Friends / leaderboard
# -------------------------------------------------------------------

def search_user(q, uid):
    q = (q or "").strip()

    if not q:
        return []

    rows = _rows(
        supabase.table("profiles")
        .select("id,user_id,name,username,xp,level,streak")
        .neq("id", uid)
        .or_(
            f"user_id.ilike.%{q}%,"
            f"username.ilike.%{q}%,"
            f"name.ilike.%{q}%"
        )
        .limit(20)
        .execute()
    )

    return rows


def add_friend(uid, fid):
    if uid == fid:
        return False, "You cannot add yourself."

    try:
        existing = _first(
            supabase.table("friends")
            .select("id,status")
            .eq("user_id", uid)
            .eq("friend_user_id", fid)
            .limit(1)
            .execute()
        )

        if existing:
            status = existing.get("status", "pending")
            if status == "accepted":
                return False, "Already friends."
            return False, "Friend request already sent."

        now = datetime.now().isoformat()

        supabase.table("friends").insert(
            {
                "user_id": uid,
                "friend_user_id": fid,
                "status": "accepted",
                "created_at": now,
            }
        ).execute()

        return True, "Friend added."

    except Exception as e:
        return False, str(e)


def get_friends(uid):
    rows = _rows(
        supabase.table("friends")
        .select("friend_user_id")
        .eq("user_id", uid)
        .eq("status", "accepted")
        .execute()
    )

    ids = [r["friend_user_id"] for r in rows]

    if not ids:
        return []

    return _rows(
        supabase.table("profiles")
        .select("id,user_id,name,username,xp,level,streak")
        .in_("id", ids)
        .order("xp", desc=True)
        .execute()
    )


def get_leaderboard(limit=50):
    return _rows(
        supabase.table("profiles")
        .select("id,user_id,name,username,xp,level,streak")
        .order("xp", desc=True)
        .order("level", desc=True)
        .limit(limit)
        .execute()
    )


# -------------------------------------------------------------------
# Anti-cheat
# -------------------------------------------------------------------

def record_anticheat(uid, module, event, details=""):
    supabase.table("anti_cheat_events").insert(
        {
            "user_id": uid,
            "module": module,
            "event_type": event,
            "details": details,
        }
    ).execute()


# -------------------------------------------------------------------
# Badges
# -------------------------------------------------------------------

def check_badges(uid):
    user = get_user(uid)

    if not user:
        return

    candidates = []

    if int(user.get("xp") or 0) >= 100:
        candidates.append("First 100 XP")

    if int(user.get("questions_solved") or 0) >= 50:
        candidates.append("50 Questions Solved")

    if int(user.get("streak") or 0) >= 7:
        candidates.append("7-Day Streak")

    if int(user.get("interview_completed") or 0) >= 3:
        candidates.append("Interview Ready")

    if not candidates:
        return

    existing = {
        r["badge"]
        for r in _rows(
            supabase.table("badges")
            .select("badge")
            .eq("user_id", uid)
            .execute()
        )
    }

    new_badges = [
        {
            "user_id": uid,
            "badge": badge,
            "created_at": datetime.now().isoformat(),
        }
        for badge in candidates
        if badge not in existing
    ]

    if new_badges:
        supabase.table("badges").insert(new_badges).execute()


def get_badges(uid):
    return _rows(
        supabase.table("badges")
        .select("badge,created_at")
        .eq("user_id", uid)
        .order("created_at", desc=True)
        .execute()
    )