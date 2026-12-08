import os
import streamlit as st
from supabase import create_client
from database import init_database, create_user, login_user as db_login
from auth import login_user

init_database()
st.markdown('<div style="text-align:center;padding:30px"><h1>🎮 AI PrepArena</h1><p>Learn • Practice • Compete • Grow</p></div>', unsafe_allow_html=True)

_, c, _ = st.columns([1, 1.5, 1])
with c:
    a, b = st.tabs(['🔐 Sign In', '🚀 Sign Up'])
    with a:
        login = st.text_input('Username or Email', key='signin_login')
        pw = st.text_input('Password', type='password', key='signin_password')
        if st.button('🔐 Sign In', use_container_width=True):
            if not login or not pw:
                st.warning('Enter both fields.')
            else:
                u = db_login(login, pw)
                if u:
                    login_user(u)
                    st.rerun()
                else:
                    st.error('Invalid username/email or password.')

        with st.expander('🔑 Forgot Password?'):
            reset_email = st.text_input('Enter your registered email', key='reset_email')
            if st.button('📧 Send Reset Link', use_container_width=True):
                if '@' not in reset_email or '.' not in reset_email.split('@')[-1]:
                    st.warning('Enter a valid email address.')
                else:
                    try:
                        url = os.getenv('SUPABASE_URL') or st.secrets.get('SUPABASE_URL', '')
                        key = os.getenv('SUPABASE_KEY') or st.secrets.get('SUPABASE_KEY', '')
                        sb = create_client(url, key)
                        sb.auth.reset_password_for_email(
                            reset_email.strip().lower(),
                            {'redirect_to': 'https://ai-preparena.streamlit.app'}
                        )
                        st.success('Password reset link sent! Check your inbox.')
                    except Exception as e:
                        st.error(f'Could not send reset link: {e}')

    with b:
        name = st.text_input('Full Name', key='signup_full_name')
        username = st.text_input('Username', key='signup_username')
        email = st.text_input('Email', key='signup_email')
        pw = st.text_input('Password', type='password', key='signup_password')
        cpw = st.text_input('Confirm Password', type='password', key='signup_confirm_password')
        if st.button('🚀 Create Account', use_container_width=True):
            if not all([name.strip(), username.strip(), email.strip(), pw]):
                st.warning('Fill all fields.')
            elif '@' not in email or '.' not in email.split('@')[-1]:
                st.warning('Enter a valid email.')
            elif len(pw) < 6:
                st.warning('Password must contain at least 6 characters.')
            elif pw != cpw:
                st.error('Passwords do not match.')
            else:
                ok, res = create_user(name.strip(), username.strip(), email.strip().lower(), pw)
                if ok:
                    if res == 'CHECK_EMAIL':
                        st.success('Account created! Check your email to confirm the account, then sign in.')
                    else:
                        st.success(f'Account created! Your PrepArena ID is {res}. Sign in now.')
                else:
                    st.error(res)