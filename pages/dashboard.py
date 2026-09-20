import streamlit as st
from database import (
    get_user,
    get_progress,
    get_attempts,
    get_dashboard_stats,
    get_badges,
)

# -------------------------------------------------------------------
# Load current user
# -------------------------------------------------------------------

if "user" not in st.session_state or not st.session_state.user:
    st.warning("Please log in first.")
    st.stop()

uid = st.session_state.user["id"]
u = get_user(uid)

if not u:
    st.error("Could not load your profile from Supabase.")
    st.stop()

st.session_state.user = u

# Real dashboard statistics
stats = get_dashboard_stats(uid)
progress = get_progress(uid)
attempts = get_attempts(uid, 6)
badges = get_badges(uid)

xp = int(stats["xp"])
level = int(stats["level"])
streak = int(stats["streak"])
questions = int(stats["questions_solved"])
tests = int(stats["tests_completed"])
interviews = int(stats["interview_completed"])
average_score = float(stats["average_score"])

# Level progress: every 500 XP = next level
current_level_xp = xp % 500
level_percent = int((current_level_xp / 500) * 100)

# -------------------------------------------------------------------
# Header
# -------------------------------------------------------------------

st.markdown(
    f"""
    <div class="hero">
        <h1>🎮 Welcome back, {u.get("name", "Student")}!</h1>
        <p>Your PrepArena dashboard is powered by your real completed activity.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------------
# Main metrics
# -------------------------------------------------------------------

a, b, c, d = st.columns(4)

a.metric("🔥 Streak", f"{streak} days")
b.metric("⭐ XP", f"{xp:,}")
c.metric("🏆 Level", level)
d.metric("📝 Questions", f"{questions:,}")

st.divider()

# -------------------------------------------------------------------
# Level progress
# -------------------------------------------------------------------

st.subheader("🆙 Level Progress")

st.progress(level_percent)

if level_percent == 0:
    st.caption(f"Level {level} • {xp:,} total XP • 500 XP needed for the next level.")
else:
    remaining = 500 - current_level_xp
    st.caption(
        f"Level {level} • {current_level_xp}/500 XP in this level "
        f"• {remaining} XP to the next level."
    )

# -------------------------------------------------------------------
# Performance overview
# -------------------------------------------------------------------

st.subheader("📊 Performance Overview")

p1, p2, p3 = st.columns(3)

p1.metric("🎯 Average Score", f"{average_score:.1f}%")
p2.metric("📚 Tests Completed", f"{tests:,}")
p3.metric("🎤 Interviews", f"{interviews:,}")

st.divider()

# -------------------------------------------------------------------
# Skill progress
# -------------------------------------------------------------------

st.subheader("📚 Skill Progress")

skills = [
    "Python",
    "Java",
    "SQL",
    "C",
    "DSA",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "OOP",
    "Machine Learning",
    "Data Analytics",
]

skill_cols = st.columns(3)

for i, subject in enumerate(skills):
    value = float(progress.get(subject, 0) or 0)
    value = max(0, min(100, value))

    with skill_cols[i % 3]:
        st.write(f"**{subject}** — {value:.0f}%")
        st.progress(int(value))

st.divider()

# -------------------------------------------------------------------
# Recent activity
# -------------------------------------------------------------------

st.subheader("📈 Recent Activity")

if not attempts:
    st.info(
        "No completed activity yet. Start a Practice, Aptitude test, "
        "Daily Challenge, or other activity."
    )
else:
    for activity in attempts:
        module = activity.get("module", "Activity")
        topic = activity.get("topic") or "General"
        score = float(activity.get("score") or 0)
        total = float(activity.get("total") or 0)
        xp_earned = int(activity.get("xp_earned") or 0)

        if total:
            percentage = (score / total) * 100
        else:
            percentage = 0

        created = activity.get("created_at", "")
        if isinstance(created, str) and len(created) >= 10:
            created = created[:10]

        st.write(
            f"**{module}** · {topic} · "
            f"{score:.0f}/{total:.0f} ({percentage:.0f}%) · "
            f"**+{xp_earned} XP**"
            + (f" · {created}" if created else "")
        )

st.divider()

# -------------------------------------------------------------------
# Badges
# -------------------------------------------------------------------

st.subheader("🏅 Your Badges")

if not badges:
    st.info("No badges earned yet. Keep practicing to unlock your first badge!")
else:
    badge_cols = st.columns(4)

    for i, badge in enumerate(badges):
        with badge_cols[i % 4]:
            st.success(badge.get("badge", "Badge"))

st.caption(
    "All values above are loaded from your Supabase profile, progress, "
    "attempts, and badges."
)
