import streamlit as st
from database import (
    get_user,
    get_progress,
    get_attempts,
    get_dashboard_stats,
    get_badges,
)

if "user" not in st.session_state or not st.session_state.user:
    st.warning("Please log in first.")
    st.stop()

uid = st.session_state.user["id"]
u = get_user(uid)

if not u:
    st.error("Could not load your profile from Supabase.")
    st.stop()

st.session_state.user = u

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

current_level_xp = xp % 500
level_percent = int((current_level_xp / 500) * 100)

st.markdown(
    f"""
    <div class="hero">
        <h2 style="margin:0 0 6px 0;">Welcome back, {u.get("name", "Student")}</h2>
        <p style="margin:0;opacity:0.8;">Your PrepArena dashboard is powered by your real completed activity.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
a, b, c, d = st.columns(4)
a.metric("Streak", f"{streak} days")
b.metric("XP", f"{xp:,}")
c.metric("Level", level)
d.metric("Questions", f"{questions:,}")

st.divider()
st.subheader("Level Progress")
st.progress(level_percent)

if level_percent == 0:
    st.caption(f"Level {level} • {xp:,} total XP • 500 XP needed for the next level.")
else:
    remaining = 500 - current_level_xp
    st.caption(
        f"Level {level} • {current_level_xp}/500 XP in this level "
        f"• {remaining} XP to the next level."
    )

st.subheader("Performance Overview")
p1, p2, p3 = st.columns(3)
p1.metric("Average Score", f"{average_score:.1f}%")
p2.metric("Tests Completed", f"{tests:,}")
p3.metric("Interviews", f"{interviews:,}")

st.divider()
st.subheader("Skill Progress")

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
    value = max(0, min(100, float(progress.get(subject, 0) or 0)))
    with skill_cols[i % 3]:
        st.write(f"**{subject}** — {value:.0f}%")
        st.progress(int(value))

st.divider()
st.subheader("Recent Activity")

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
        percentage = (score / total) * 100 if total else 0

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
st.subheader("Your Badges")

if not badges:
    st.info("No badges earned yet. Keep practicing to unlock your first badge.")
else:
    badge_cols = st.columns(4)
    for i, badge in enumerate(badges):
        with badge_cols[i % 4]:
            st.success(badge.get("badge", "Badge"))