import streamlit as st
from ai_utils import (
    generate_interview_questions,
    evaluate_text_answer,
)
from database import (
    record_interview,
    record_anticheat,
)

u = st.session_state.user

st.title("🎤 AI Mock Interview")
st.caption(
    "One question at a time. Your answer is evaluated "
    "after you submit it."
)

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
    difficulty = st.selectbox(
        "Difficulty",
        ["Beginner", "Intermediate", "Advanced"],
    )
    count = st.selectbox(
        "Number of Questions",
        [5, 10, 15, 20],
    )

    if st.button(
        "🚀 Start Interview",
        type="primary",
        use_container_width=True,
    ):
        qs, err = generate_interview_questions(
            role,
            difficulty,
            count,
        )

        if qs:
            st.session_state.interview = {
                "role": role,
                "difficulty": difficulty,
                "questions": qs,
                "i": 0,
                "feedback": [],
                "started_at": st.session_state.get(
                    "_interview_start_time",
                    None,
                ),
            }

            record_anticheat(
                u["id"],
                "Interview",
                "INTERVIEW_STARTED",
                f"{count} | {role} | {difficulty}",
            )
            st.rerun()
        else:
            st.error(
                err or "Could not generate interview questions."
            )


else:
    t = st.session_state.interview
    i = t["i"]
    total = len(t["questions"])

    if i < total:
        current = t["questions"][i]
        question = current["question"]

        st.progress(
            i / total,
            text=f"Question {i + 1} of {total}",
        )
        st.info(question)
        st.caption(
            "Focus: "
            + current.get("focus", "General")
        )

        answer = st.text_area(
            "Your answer",
            height=180,
            key=f"int_{i}",
        )

        if st.button(
            "➡️ Submit Answer",
            type="primary",
            use_container_width=True,
        ):
            if not answer.strip():
                st.warning(
                    "Please answer before submitting."
                )
            else:
                evaluation = evaluate_text_answer(
                    question,
                    answer,
                    10,
                ) or {
                    "score": 0,
                    "max_score": 10,
                    "feedback": (
                        "AI evaluation unavailable."
                    ),
                    "missing_points": [],
                }

                t["feedback"].append(
                    (
                        question,
                        answer,
                        evaluation,
                    )
                )
                t["i"] += 1
                st.rerun()

    else:
        scores = [
            float(item[2].get("score", 0))
            for item in t["feedback"]
        ]

        avg_10 = (
            sum(scores) / max(1, len(scores))
        )
        avg_100 = avg_10 * 10

        # Interview XP: completion + performance.
        xp = max(
            25,
            min(250, int(25 + avg_100 * 1.5)),
        )

        feedback_text = "\n\n".join(
            str(item[2].get("feedback", ""))
            for item in t["feedback"]
        )

        record_interview(
            u["id"],
            t["role"],
            avg_100,
            feedback_text,
            xp,
        )

        record_anticheat(
            u["id"],
            "Interview",
            "INTERVIEW_COMPLETED",
            f"{avg_100:.1f}/100 | XP={xp}",
        )

        st.success(
            f"Interview complete — "
            f"{avg_100:.1f}/100 • +{xp} XP"
        )

        for n, (question, answer, evaluation) in enumerate(
            t["feedback"],
            1,
        ):
            st.markdown(
                f"### Q{n}: {question}"
            )
            st.write(
                f"**Score:** "
                f"{evaluation.get('score', 0)}/"
                f"{evaluation.get('max_score', 10)}"
            )
            st.write(
                evaluation.get("feedback", "")
            )

            missing = evaluation.get(
                "missing_points",
                [],
            )
            st.write(
                "**Missing concepts:** "
                + (
                    ", ".join(map(str, missing))
                    if missing
                    else "None"
                )
            )

        if st.button("🔄 New Interview"):
            st.session_state.interview = None
            st.rerun()
