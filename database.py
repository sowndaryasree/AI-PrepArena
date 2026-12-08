import streamlit as st
from database import (
    get_user,
    get_badges,
    get_attempts,
    get_dashboard_stats,
    update_profile_info,
    change_user_password,
)

if "user" not in st.session_state:
    st.warning("Please sign in first.")
    st.stop()

current = st.session_state.user
u = get_user(current["id"])
if not u:
    st.error("Could not load your profile.")
    st.stop()

if current.get("avatar"):
    u["avatar"] = current["avatar"]

st.session_state.user = u
stats = get_dashboard_stats(u["id"])

name = (u.get("name") or "Student").strip()
initials = "".join(p[0].upper() for p in name.split()[:2]) or "ST"
avatar = st.session_state.get("user_avatar") or u.get("avatar") or initials

st.title("Profile")
st.caption("Manage your account, avatar, security, and activity history.")

a, b, c, d, e = st.columns(5)
a.metric("XP", f"{stats['xp']:,}")
b.metric("Level", stats["level"])
c.metric("Streak", f"{stats['streak']} days")
d.metric("Questions", stats["questions_solved"])
e.metric("Avg Score", f"{stats['average_score']:.0f}%")

st.divider()

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Account & Avatar")
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:12px;
        background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);margin-bottom:14px;">
            <div style="width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,#38bdf8,#818cf8);
            display:flex;align-items:center;justify-content:center;font-weight:700;font-size:16px;color:#0f172a;">
                {avatar}
            </div>
            <div>
                <div style="font-weight:600;font-size:16px;">{name}</div>
                <div style="font-size:13px;opacity:0.75;">@{u['username']} • ID: {u['user_id']}</div>
                <div style="font-size:12px;opacity:0.6;">{u['email']}</div>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    avatar_choices = [initials, "DEV", "AI", "ML", "DS", "CSE", "PRO", "ACE"]
    avatar_choices = list(dict.fromkeys(avatar_choices))
    default_idx = avatar_choices.index(avatar) if avatar in avatar_choices else 0

    with st.form("profile_update_form"):
        new_name = st.text_input("Display Name", value=name)
        selected_avatar = st.selectbox("Profile Badge / Avatar", avatar_choices, index=default_idx)
        save_profile = st.form_submit_button("Save Profile", type="primary", use_container_width=True)

    if save_profile:
        if not new_name.strip():
            st.warning("Display name cannot be empty.")
        else:
            ok, msg = update_profile_info(u["id"], new_name, selected_avatar)
            if ok:
                st.session_state.user["name"] = new_name.strip()
                st.session_state.user["avatar"] = selected_avatar
                st.session_state.user_avatar = selected_avatar
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

with col_right:
    st.subheader("Change Password")
    with st.form("change_password_form", clear_on_submit=True):
        cur_pw = st.text_input("Current Password", type="password")
        new_pw = st.text_input("New Password", type="password")
        confirm_pw = st.text_input("Confirm New Password", type="password")
        update_pw = st.form_submit_button("Update Password", use_container_width=True)

    if update_pw:
        if not cur_pw or not new_pw or not confirm_pw:
            st.warning("Fill all password fields.")
        elif len(new_pw) < 6:
            st.warning("New password must contain at least 6 characters.")
        elif new_pw != confirm_pw:
            st.error("New passwords do not match.")
        else:
            ok, msg = change_user_password(u["email"], cur_pw, new_pw)
            if ok:
                st.success(msg)
            else:
                st.error(msg)

st.divider()
st.subheader("Badges")
bs = get_badges(u["id"])
if bs:
    b_cols = st.columns(4)
    for idx, x in enumerate(bs):
        with b_cols[idx % 4]:
            st.info(x["badge"])
else:
    st.info("No badges yet. Complete activities to unlock them.")

st.divider()
st.subheader("Activity History")
acts = get_attempts(u["id"], 30)
if acts:
    for x in acts:
        total = float(x.get("total") or 0)
        score = float(x.get("score") or 0)
        pct = score / total * 100 if total else 0
        st.write(
            f"**{x['module']}** · {x.get('topic') or '-'} · "
            f"{score:.0f}/{total:.0f} ({pct:.0f}%) · +{x.get('xp_earned', 0)} XP"
        )
else:
    st.info("No activity yet.")