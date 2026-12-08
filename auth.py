import streamlit as st

def is_logged_in():
    return bool(st.session_state.get("user"))

def login_user(user):
    st.session_state.user = user
    if "user_avatar" not in st.session_state:
        name = (user.get("name") or "ST").strip()
        initials = "".join(p[0].upper() for p in name.split()[:2]) or "ST"
        st.session_state.user_avatar = user.get("avatar") or initials

def logout_user():
    # Clear all assessment/session state so another account starts cleanly.
    for key in list(st.session_state.keys()):
        del st.session_state[key]