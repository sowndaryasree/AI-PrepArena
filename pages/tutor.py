import streamlit as st
from ai_utils import ask_ai, clean_ai_error
from database import update_progress, record_anticheat

if "user" not in st.session_state:
    st.warning("Please sign in first.")
    st.stop()

u = st.session_state.user
st.title("AI Tutor")
st.caption("Powered by Groq Cloud AI.")

topic = st.text_input(
    "Topic",
    value=st.session_state.get("tutor_topic", ""),
    placeholder="e.g. deadlock, SQL joins, Python decorators",
)
question = st.text_area(
    "What do you want to learn?",
    placeholder="Ask anything about the topic...",
    height=120,
)

a, b, c = st.columns(3)
simple = a.button("Simple Explanation", icon=":material/lightbulb:", use_container_width=True)
detailed = b.button("Detailed Guide", icon=":material/menu_book:", use_container_width=True)
quiz = c.button("Practice Quiz", icon=":material/quiz:", use_container_width=True)

if simple or detailed or quiz:
    if not topic.strip():
        st.warning("Enter a topic first.")
    else:
        topic = topic.strip()
        st.session_state.tutor_topic = topic
        record_anticheat(u["id"], "AI Tutor", "TUTOR_QUERY", topic)
        prompt = (
            f"You are a CSE placement tutor. Create 5 useful practice questions about {topic}. "
            "Do not reveal answers immediately. Mix conceptual and interview-style questions."
            if quiz
            else f"""You are a friendly CSE tutor helping a college student prepare for placements. Teach {topic}. Student request: {question or "Teach me this topic."}. Give a {"detailed" if detailed else "simple"} explanation, a practical example, common mistakes, and a small text diagram when useful."""
        )
        with st.spinner("Thinking with AI..."):
            result = ask_ai(prompt, 0.3)
        if clean_ai_error(result):
            st.error(result.replace("AI_ERROR::", ""))
        else:
            st.markdown(result)
            if not quiz:
                update_progress(u["id"], topic, 5)
                st.success("+5% learning progress recorded.")