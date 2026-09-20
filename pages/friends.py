import streamlit as st
from database import search_user,add_friend,get_friends
if "user" not in st.session_state: st.warning("Please sign in first."); st.stop()
u=st.session_state.user
st.title("👥 Friends"); st.caption("Find registered PrepArena users and build your study network.")
q=st.text_input("Search by User ID, username or name",placeholder="e.g. SOW123456 or username")
if st.button("🔎 Search",type="primary") and q.strip(): st.session_state.friend_results=search_user(q.strip(),u["id"])
results=st.session_state.get("friend_results",[])
if results:
    st.subheader("🔍 Search Results")
    for r in results:
        a,b=st.columns([5,1]); a.write(f"**{r['name']}** · `{r['user_id']}` · Level {r['level']} · ⭐ {r['xp']} XP · 🔥 {r['streak']}")
        if b.button("➕ Add",key=f"friend_{r['id']}"):
            ok,msg=add_friend(u["id"],r["id"])
            st.success(msg) if ok else st.warning(msg)
elif q.strip(): st.info("No matching registered users found.")
st.divider(); st.subheader("🤝 My Friends")
friends=get_friends(u["id"])
if not friends: st.info("No friends yet. Search for another registered user above.")
else:
    for r in friends: st.write(f"**{r['name']}** · `{r['user_id']}` · Level {r['level']} · ⭐ {r['xp']} XP · 🔥 {r['streak']}")
