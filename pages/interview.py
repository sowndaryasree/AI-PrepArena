import streamlit as st
from ai_utils import (
    generate_interview_questions,
    evaluate_text_answer,
    evaluate_spoken_answer,
    transcribe_audio,
)
from database import record_interview, record_anticheat

u = st.session_state.user

st.title("AI Mock Interview")
st.caption("Answer using your microphone for spoken communication evaluation, or switch to typed mode.")

if "interview" not in st.session_state:
    st.session_state.interview = None

if not st.session_state.interview:
    role = st.selectbox(
        "Interview Role",
        [
            "General CSE",
            "Software Developer",
            "Data Analyst",
            "AI / ML",
            "Cybersecurity",
            "Cloud / DevOps",
            "Web Developer",
        ],
    )
    difficulty = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"])
    count = st.selectbox("Number of Questions", [5, 10, 15, 20])
    mode = st.radio(
        "Response Mode",
        ["Voice (Microphone)", "Text (Typed)"],
        horizontal=True,
    )

    if st.button("Start Interview", icon=":material/mic:", type="primary", use_container_width=True):
        qs, err = generate_interview_questions(role, difficulty, count)
        if qs:
            st.session_state.interview = {
                "role": role,
                "difficulty": difficulty,
                "mode": mode,
                "questions": qs,
                "i": 0,
                "feedback": [],
            }
            record_anticheat(u["id"], "Interview", "INTERVIEW_STARTED", f"{count} | {role} | {mode}")
            st.rerun()
        else:
            st.error(err or "Could not generate interview questions.")

else:
    t = st.session_state.interview
    i = t["i"]
    total = len(t["questions"])

    if i < total:
        current = t["questions"][i]
        question = current["question"]

        st.progress(i / total, text=f"Question {i + 1} of {total}")
        st.info(question)
        st.caption("Focus: " + current.get("focus", "General"))

        is_voice = t.get("mode", "Voice (Microphone)").startswith("Voice")

        if is_voice:
            audio_val = st.audio_input("Record your spoken answer", key=f"aud_{i}")
            if st.button("Submit Spoken Answer", icon=":material/send:", type="primary", use_container_width=True):
                if not audio_val:
                    st.warning("Please record your voice response before submitting.")
                else:
                    with st.spinner("Transcribing speech and evaluating communication..."):
                        transcript, err = transcribe_audio(audio_val.getvalue(), "response.wav")
                    if err:
                        st.error(err)
                    else:
                        evaluation = evaluate_spoken_answer(question, transcript, 10) or {
                            "score": 0,
                            "max_score": 10,
                            "communication_score": 0,
                            "feedback": "AI evaluation unavailable.",
                            "communication_tips": "",
                            "missing_points": [],
                        }
                        t["feedback"].append((question, transcript, evaluation))
                        t["i"] += 1
                        st.rerun()
        else:
            answer = st.text_area("Your answer", height=180, key=f"int_{i}")
            if st.button("Submit Answer", icon=":material/send:", type="primary", use_container_width=True):
                if not answer.strip():
                    st.warning("Please answer before submitting.")
                else:
                    evaluation = evaluate_text_answer(question, answer, 10) or {
                        "score": 0,
                        "max_score": 10,
                        "feedback": "AI evaluation unavailable.",
                        "missing_points": [],
                    }
                    t["feedback"].append((question, answer, evaluation))
                    t["i"] += 1
                    st.rerun()

    else:
        scores = [float(item[2].get("score", 0)) for item in t["feedback"]]
        avg_10 = sum(scores) / max(1, len(scores))
        avg_100 = avg_10 * 10
        xp = max(25, min(250, int(25 + avg_100 * 1.5)))

        feedback_text = "\n\n".join(str(item[2].get("feedback", "")) for item in t["feedback"])
        record_interview(u["id"], t["role"], avg_100, feedback_text, xp)
        record_anticheat(u["id"], "Interview", "INTERVIEW_COMPLETED", f"{avg_100:.1f}/100 | XP={xp}")

        st.success(f"Interview complete — {avg_100:.1f}/100 • +{xp} XP")

        for n, (question, answer, evaluation) in enumerate(t["feedback"], 1):
            st.markdown(f"### Q{n}: {question}")
            st.caption(f"Your response: {answer}")
            st.write(f"**Technical Score:** {evaluation.get('score', 0)}/{evaluation.get('max_score', 10)}")
            if "communication_score" in evaluation:
                st.write(f"**Communication Score:** {evaluation.get('communication_score', 0)}/10")
            st.write(evaluation.get("feedback", ""))
            if evaluation.get("communication_tips"):
                st.info(f"**Communication Feedback:** {evaluation['communication_tips']}")
            missing = evaluation.get("missing_points", [])
            st.write("**Missing concepts:** " + (", ".join(map(str, missing)) if missing else "None"))

        if st.button("New Interview", icon=":material/refresh:"):
            st.session_state.interview = None
            st.rerun()