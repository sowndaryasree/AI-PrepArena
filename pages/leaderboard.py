import streamlit as st
from database import get_leaderboard

if "user" not in st.session_state:
    st.warning("Please sign in first.")
    st.stop()

u = st.session_state.user
st.title("Leaderboard")
st.caption("Live leaderboard from registered PrepArena users.")

rows = get_leaderboard(50)
if not rows:
    st.info("No players yet.")
else:
    my_rank = next((i for i, r in enumerate(rows, 1) if r["id"] == u["id"]), None)
    if my_rank:
        st.success(f"Your rank: #{my_rank} • {rows[my_rank-1]['xp']} XP • Level {rows[my_rank-1]['level']}")
    for i, r in enumerate(rows, 1):
        c = st.columns([1, 4, 2, 2, 2])
        c[0].write(f"**#{i}**")
        c[1].write(f"**{r['name']}** · `{r['user_id']}`")
        c[2].write(f"Level {r['level']}")
        c[3].write(f"{r['xp']} XP")
        c[4].write(f"{r['streak']}d streak")