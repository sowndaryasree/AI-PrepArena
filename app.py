import streamlit as st
from database import init_database
from auth import is_logged_in, logout_user

st.set_page_config(
    page_title="AI PrepArena",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_database()

st.markdown(
    """<style>
    [data-testid="stSidebar"]{min-width:245px}
    .block-container{padding-top:1.5rem}
    .hero{padding:24px 28px;border-radius:18px;
          background:linear-gradient(135deg,rgba(49,130,206,.22),rgba(128,90,213,.18));
          border:1px solid rgba(255,255,255,.08)}
    </style>""",
    unsafe_allow_html=True,
)

if not is_logged_in():
    pg = st.navigation([
        st.Page("pages/login.py", title="Sign In", icon="🔐")
    ])
    pg.run()
else:
    user = st.session_state.user

    with st.sidebar:
        st.markdown("## 🎮 AI PrepArena")
        st.caption(f"Signed in as **{user.get('name', 'Student')}**")
        st.caption(f"ID: `{user.get('user_id', '-')}`")
        st.divider()

        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()

        st.divider()
        st.caption("Learn • Practice • Compete • Grow")
        st.caption("Local AI: Ollama")

    pages = [
        st.Page("pages/dashboard.py", title="Dashboard", icon="🏠"),
        st.Page("pages/learn.py", title="Learn", icon="📚"),
        st.Page("pages/practice.py", title="Practice", icon="📝"),
        st.Page("pages/aptitude.py", title="Aptitude", icon="🧠"),
        st.Page("pages/tutor.py", title="AI Tutor", icon="🤖"),
        st.Page("pages/materials.py", title="Study Materials", icon="📄"),
        st.Page("pages/interview.py", title="AI Interview", icon="🎤"),
        st.Page("pages/challenges.py", title="Daily Challenge", icon="🏆"),
        st.Page("pages/leaderboard.py", title="Leaderboard", icon="🥇"),
        st.Page("pages/friends.py", title="Friends", icon="👥"),
        st.Page("pages/profile.py", title="Profile", icon="👤"),
    ]

    st.navigation(pages).run()
