import streamlit as st
from data import SUBJECTS
from database import get_progress, update_progress, record_attempt, record_anticheat
from ai_utils import generate_lesson, generate_questions

if "user" not in st.session_state:
    st.warning("Please sign in first.")
    st.stop()

u = st.session_state.user
st.title("Learn")
st.caption("Study a topic, then complete its quiz to increase real progress.")

for k, v in [("lesson_topic", None), ("lesson_text", None), ("learn_quiz", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

cat = st.selectbox("Category", list(SUBJECTS), key="learn_category")
progress = get_progress(u["id"])

for subject in SUBJECTS[cat]:
    value = float(progress.get(subject, 0))
    with st.expander(f"{subject} — {value:.0f}%"):
        a, b = st.columns(2)
        if a.button("Start Lesson", icon=":material/menu_book:", key=f"lesson_{subject}"):
            with st.spinner("Preparing lesson..."):
                lesson = generate_lesson(subject)
            if lesson:
                st.session_state.lesson_topic = subject
                st.session_state.lesson_text = lesson
                st.session_state.tutor_topic = subject
                st.rerun()
            else:
                st.error("AI lesson could not be generated right now. Please try again.")

        if b.button("Take 5-Question Quiz", icon=":material/quiz:", key=f"quiz_{subject}"):
            with st.spinner("Preparing quiz..."):
                qs, err = generate_questions(subject, "MCQ", "Beginner", 5)
            if qs and len(qs) >= 5:
                st.session_state.learn_quiz = {
                    "topic": subject,
                    "questions": qs[:5],
                    "i": 0,
                    "score": 0,
                }
                record_anticheat(u["id"], "Learn", "QUIZ_STARTED", subject)
                st.rerun()
            else:
                st.error(err or "Could not generate the quiz.")

        if st.session_state.lesson_topic == subject and st.session_state.lesson_text:
            st.markdown(st.session_state.lesson_text)

        qz = st.session_state.learn_quiz
        if qz and qz["topic"] == subject and qz["i"] < len(qz["questions"]):
            i = qz["i"]
            q = qz["questions"][i]
            opts = q.get("options", {})
            ans = st.radio(
                f"Quiz {i+1}/5 — {q['question']}",
                list(opts),
                format_func=lambda k: f"{k}. {opts[k]}",
                key=f"learn_{subject}_{i}",
                index=None,
            )
            if st.button("Submit Answer", key=f"learn_submit_{subject}_{i}", type="primary"):
                if ans is None:
                    st.warning("Choose an answer first.")
                else:
                    qz["score"] += int(ans == q.get("answer"))
                    qz["i"] += 1
                    if qz["i"] >= len(qz["questions"]):
                        score = qz["score"]
                        record_attempt(u["id"], "Learn Quiz", subject, score, 5, score * 2)
                        record_anticheat(u["id"], "Learn", "QUIZ_SUBMITTED", f"{score}/5 | {subject}")
                        if score >= 3:
                            update_progress(u["id"], subject, 10)
                        st.session_state.learn_quiz = None
                        st.success(
                            f"Quiz complete: {score}/5. "
                            + ("Progress increased by 10%." if score >= 3 else "Score at least 3/5 to increase progress.")
                        )
                    else:
                        st.rerun()