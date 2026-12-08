import os
import streamlit as st
from supabase import create_client
from database import init_database, create_user, login_user as db_login
from auth import login_user

BRAND_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="54" height="54">
  <defs>
    <linearGradient id="paLoginGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#818cf8"/>
    </linearGradient>
  </defs>
  <rect x="4" y="4" width="56" height="56" rx="14" fill="#0f172a" stroke="url(#paLoginGrad)" stroke-width="3"/>
  <path d="M22 42V22h11c5 0 8 2.8 8 7.2S38 36.4 33 36.4H26.5V42H22zm4.5-9.2h6c2.6 0 4-1.3 4-3.6s-1.4-3.6-4-3.6h-6v7.2z" fill="url(#paLoginGrad)"/>
  <circle cx="45" cy="42" r="3" fill="#38bdf8"/>
</svg>
"""

init_database()

st.markdown(
    f"""<div style="text-align:center;padding:28px 16px 20px;">
        <div style="display:inline-block;margin-bottom:10px;">{BRAND_SVG}</div>
        <h1 style="margin:0;font-size:2rem;letter-spacing:-0.02em;">AI PrepArena</h1>
        <p style="opacity:0.72;margin-top:6px;">Learn • Practice • Compete • Grow</p>
    </div>""",
    unsafe_allow_html=True,
)

_, c, _ = st.columns([1, 1.4, 1])
with c:
    a, b = st.tabs(["Sign In", "Create Account"])

    with a:
        with st.form("signin_form", clear_on_submit=False):
            login = st.text_input("Username, Email, or PrepArena ID")
            pw = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)

        if submitted:
            if not login or not pw:
                st.warning("Enter both fields.")
            else:
                u = db_login(login, pw)
                if u:
                    login_user(u)
                    st.rerun()
                else:
                    st.error("Invalid username/email or password.")

        with st.expander("Forgot Password?"):
            with st.form("reset_form", clear_on_submit=False):
                reset_email = st.text_input("Registered Email")
                send_reset = st.form_submit_button("Send Password Reset Link", use_container_width=True)

            if send_reset:
                if "@" not in reset_email or "." not in reset_email.split("@")[-1]:
                    st.warning("Enter a valid email address.")
                else:
                    try:
                        url = os.getenv("SUPABASE_URL") or st.secrets.get("SUPABASE_URL", "")
                        key = os.getenv("SUPABASE_KEY") or st.secrets.get("SUPABASE_KEY", "")
                        sb = create_client(url, key)
                        sb.auth.reset_password_for_email(
                            reset_email.strip().lower(),
                            {"redirect_to": "https://ai-preparena.streamlit.app"},
                        )
                        st.success("Password reset link sent. Check your inbox.")
                    except Exception as e:
                        st.error(f"Could not send reset link: {e}")

    with b:
        with st.form("signup_form", clear_on_submit=False):
            name = st.text_input("Full Name")
            username = st.text_input("Username")
            email = st.text_input("Email")
            pw = st.text_input("Password", type="password")
            cpw = st.text_input("Confirm Password", type="password")
            created = st.form_submit_button("Create Account", type="primary", use_container_width=True)

        if created:
            if not all([name.strip(), username.strip(), email.strip(), pw]):
                st.warning("Fill all fields.")
            elif "@" not in email or "." not in email.split("@")[-1]:
                st.warning("Enter a valid email.")
            elif len(pw) < 6:
                st.warning("Password must contain at least 6 characters.")
            elif pw != cpw:
                st.error("Passwords do not match.")
            else:
                ok, res = create_user(name.strip(), username.strip(), email.strip().lower(), pw)
                if ok:
                    if res == "CHECK_EMAIL":
                        st.success("Account created. Check your email to confirm, then sign in.")
                    else:
                        st.success(f"Account created. Your PrepArena ID is {res}. Sign in now.")
                else:
                    st.error(res)