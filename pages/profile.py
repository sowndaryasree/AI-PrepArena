import streamlit as st
from database import get_user,get_badges,get_attempts,get_dashboard_stats
if "user" not in st.session_state: st.warning("Please sign in first."); st.stop()
u=get_user(st.session_state.user["id"])
if not u: st.error("Could not load your profile."); st.stop()
st.session_state.user=u; stats=get_dashboard_stats(u["id"])
st.title("👤 Profile"); st.caption("Your account, achievements and real activity history.")
a,b,c,d,e=st.columns(5); a.metric("⭐ XP",stats["xp"]); b.metric("🏆 Level",stats["level"]); c.metric("🔥 Streak",f"{stats['streak']} days"); d.metric("📝 Questions",stats["questions_solved"]); e.metric("🎯 Avg Score",f"{stats['average_score']:.0f}%")
st.divider(); st.subheader("Account")
st.write(f"**Name:** {u['name']}"); st.write(f"**Username:** `{u['username']}`"); st.write(f"**Email:** {u['email']}"); st.write(f"**PrepArena ID:** `{u['user_id']}`")
st.divider(); st.subheader("🏅 Badges"); bs=get_badges(u["id"])
if bs:
    for x in bs: st.success(f"🏅 {x['badge']}")
else: st.info("No badges yet. Complete activities to unlock them.")
st.divider(); st.subheader("📊 Activity History"); acts=get_attempts(u["id"],30)
if acts:
    for x in acts:
        total=float(x.get("total") or 0); score=float(x.get("score") or 0); pct=score/total*100 if total else 0
        st.write(f"**{x['module']}** · {x.get('topic') or '-'} · {score:.0f}/{total:.0f} · {pct:.0f}% · +{x.get('xp_earned',0)} XP")
else: st.info("No activity yet.")
