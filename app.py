import streamlit as st
from database import init_database
from auth import is_logged_in, logout_user

BRAND_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="32" height="32"><defs><linearGradient id="paGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#38bdf8"/><stop offset="100%" stop-color="#818cf8"/></linearGradient></defs><rect x="4" y="4" width="56" height="56" rx="14" fill="#0f172a" stroke="url(#paGrad)" stroke-width="3"/><path d="M22 42V22h11c5 0 8 2.8 8 7.2S38 36.4 33 36.4H26.5V42H22zm4.5-9.2h6c2.6 0 4-1.3 4-3.6s-1.4-3.6-4-3.6h-6v7.2z" fill="url(#paGrad)"/><circle cx="45" cy="42" r="3" fill="#38bdf8"/></svg>'

AVATAR_COLORS = {
    "Ocean Blue": "linear-gradient(135deg,#38bdf8,#818cf8)",
    "Emerald Mint": "linear-gradient(135deg,#10b981,#06b6d4)",
    "Sunset Coral": "linear-gradient(135deg,#f43f5e,#fb923c)",
    "Royal Violet": "linear-gradient(135deg,#a855f7,#ec4899)",
    "Solar Gold": "linear-gradient(135deg,#f59e0b,#eab308)",
    "Cyber Slate": "linear-gradient(135deg,#64748b,#94a3b8)",
}

st.set_page_config(
    page_title="AI PrepArena",
    page_icon=BRAND_SVG,
    layout="wide",
    initial_sidebar_state="expanded",
)

init_database()

st.markdown(
    """<style>
    /* Hide only the right-side toolbar & deploy menu, keep sidebar toggle visible */
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    #MainMenu {
        display: none !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Pin sidebar expand button neatly to the top-left corner when collapsed */
    [data-testid="stExpandSidebarButton"] {
        position: fixed !important;
        top: 14px !important;
        left: 14px !important;
        z-index: 999999 !important;
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
        color: #f8fafc !important;
        visibility: visible !important;
        opacity: 1 !important;
        transition: background 0.2s ease, border-color 0.2s ease;
    }
    [data-testid="stSidebarCollapseButton"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 8px !important;
        color: #f8fafc !important;
        transition: background 0.2s ease, border-color 0.2s ease;
    }
    [data-testid="stExpandSidebarButton"]:hover,
    [data-testid="stSidebarCollapseButton"]:hover {
        background: rgba(56, 189, 248, 0.22) !important;
        border-color: #38bdf8 !important;
    }

    /* Hide "Press Enter to apply" hint */
    [data-testid="InputInstructions"] {
        display: none !important;
    }

    [data-testid="stSidebar"] {
        min-width: 245px;
    }
    .block-container {
        padding-top: 2rem;
        max-width: 1180px;
    }
    .hero {
        padding: 24px 28px;
        border-radius: 16px;
        background: linear-gradient(135deg, rgba(56, 189, 248, 0.14), rgba(129, 140, 248, 0.12));
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .sidebar-user-card {
        padding: 12px 14px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 10px;
    }
    </style>""",
    unsafe_allow_html=True,
)

if not is_logged_in():
    pg = st.navigation([
        st.Page("pages/login.py", title="Sign In", icon=":material/login:")
    ])
    pg.run()
else:
    user = st.session_state.user
    name = (user.get("name") or "Student").strip()
    raw_avatar = st.session_state.get("user_avatar") or user.get("avatar") or "🤖|Ocean Blue"
    if "|" in raw_avatar:
        avatar_icon, color_name = raw_avatar.split("|", 1)
    else:
        avatar_icon, color_name = raw_avatar, "Ocean Blue"
    bg_grad = AVATAR_COLORS.get(color_name, AVATAR_COLORS["Ocean Blue"])

    with st.sidebar:
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">{BRAND_SVG}<span style="font-size:18px;font-weight:700;letter-spacing:-0.02em;">AI PrepArena</span></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="sidebar-user-card"><div style="display:flex;align-items:center;gap:10px;"><div style="width:38px;height:38px;border-radius:50%;background:{bg_grad};display:flex;align-items:center;justify-content:center;font-size:19px;">{avatar_icon}</div><div><div style="font-weight:600;font-size:14px;line-height:1.2;">{name}</div><div style="font-size:12px;opacity:0.7;">ID: {user.get("user_id", "-")}</div></div></div></div>',
            unsafe_allow_html=True,
        )

        if st.button("Sign Out", icon=":material/logout:", use_container_width=True):
            logout_user()
            st.rerun()

        st.divider()
        st.caption("Learn • Practice • Compete • Grow")
        st.caption("Cloud AI: Groq")

    pages = [
        st.Page("pages/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
        st.Page("pages/learn.py", title="Learn", icon=":material/menu_book:"),
        st.Page("pages/practice.py", title="Practice", icon=":material/edit_note:"),
        st.Page("pages/aptitude.py", title="Aptitude", icon=":material/psychology:"),
        st.Page("pages/tutor.py", title="AI Tutor", icon=":material/smart_toy:"),
        st.Page("pages/materials.py", title="Study Materials", icon=":material/description:"),
        st.Page("pages/interview.py", title="AI Interview", icon=":material/mic:"),
        st.Page("pages/challenges.py", title="Daily Challenge", icon=":material/emoji_events:"),
        st.Page("pages/leaderboard.py", title="Leaderboard", icon=":material/leaderboard:"),
        st.Page("pages/friends.py", title="Friends", icon=":material/group:"),
        st.Page("pages/profile.py", title="Profile", icon=":material/person:"),
    ]

    st.navigation(pages).run()