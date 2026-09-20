import streamlit as st

def is_logged_in():
    return bool(st.session_state.get("user"))

def login_user(user):
    st.session_state.user = user

def logout_user():
    # Clear all assessment/session state so another account starts cleanly.
    for key in list(st.session_state.keys()):
        del st.session_state[key]
