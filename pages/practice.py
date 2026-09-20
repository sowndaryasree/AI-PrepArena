import streamlit as st
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
from data import TOPICS, FALLBACK_MCQ
from ai_utils import generate_questions, evaluate_text_answer
from database import (
    record_attempt,
    update_progress,
    record_anticheat,
    calculate_attempt_xp,
)

user = st.session_state.user

st.title("📝 Practice Arena")
st.caption(
    "Assessment mode: answers are hidden while you test. "
    "Choose the exact number of questions you want."
)


def grade_test(test):
    scores = []
    feedback = []
    qtype = test["qtype"]

    mark_map = {
        "Short Answer": 2,
        "2 Mark": 2,
        "5 Mark": 5,
        "10 Mark": 10,
        "16 Mark": 16,
        "Coding": 10,
    }

    for i, question in enumerate(test["questions"]):
        answer = test["answers"].get(i)
        correct = question.get("answer")
        ok = False

        if qtype == "MCQ":
            ok = answer == correct

        elif qtype == "MSQ":
            ok = set(answer or []) == set(correct or [])

        elif qtype == "True / False":
            ok = (answer == "True") == bool(correct)

        elif qtype == "Numerical":
            try:
                tolerance = float(
                    question.get("tolerance", 0)
                )
                ok = abs(
                    float(answer) - float(correct)
                ) <= tolerance
            except Exception:
                ok = False

        elif qtype in mark_map:
            evaluation = evaluate_text_answer(
                question["question"],
                str(answer or ""),
                mark_map[qtype],
            ) or {
                "score": 0,
                "max_score": mark_map[qtype],
                "feedback": "Evaluation unavailable.",
                "missing_points": [],
            }

            scores.append(
                float(evaluation.get("score", 0))
            )
            feedback.append(
                (
                    i,
                    evaluation,
                    question.get("answer", ""),
                )
            )
            continue

        scores.append(1 if ok else 0)
        feedback.append(
            (
                i,
                None,
                question.get("explanation", ""),
            )
        )

    max_total = sum(
        mark_map.get(qtype, 1)
        for _ in test["questions"]
    )
    score = sum(scores)

    xp = calculate_attempt_xp(
        score,
        max_total,
        base_xp=100,
    )

    record_attempt(
        user["id"],
        "Practice",
        test["topic"],
        score,
        max_total,
        xp,
    )

    update_progress(
        user["id"],
        test["topic"],
        5,
    )

    record_anticheat(
        user["id"],
        "Practice",
        "TEST_SUBMITTED",
        f"score={score}/{max_total}; "
        f"questions={len(test['questions'])}; XP={xp}",
    )

    test["submitted"] = True
    test["result"] = (
        score,
        max_total,
        feedback,
        xp,
    )


def new_test():
    st.session_state.practice_test = None


if "practice_test" not in st.session_state:
    st.session_state.practice_test = None


if not st.session_state.practice_test:
    default_topic = st.session_state.get(
        "practice_topic",
        TOPICS[0],
    )

    topic = st.selectbox(
        "Subject / Topic",
        TOPICS,
        index=(
            TOPICS.index(default_topic)
            if default_topic in TOPICS
            else 0
        ),
    )

    qtype = st.selectbox(
        "Question Type",
        [
            "MCQ",
            "MSQ",
            "True / False",
            "Numerical",
            "Short Answer",
            "2 Mark",
            "5 Mark",
            "10 Mark",
            "16 Mark",
            "Coding",
        ],
    )

    difficulty = st.select_slider(
        "Difficulty",
        ["Beginner", "Intermediate", "Advanced"],
        value="Intermediate",
    )

    count = st.selectbox(
        "Number of Questions",
        [5, 10, 15, 20, 25, 50],
    )

    if st.button(
        "🚀 Generate Practice",
        use_container_width=True,
        type="primary",
    ):
        qs = None
        err = None

        # Fast curated bank for MCQ when available.
        if (
            qtype == "MCQ"
            and topic in FALLBACK_MCQ
            and len(FALLBACK_MCQ[topic]) >= count
        ):
            qs = [
                {
                    "question": q,
                    "options": dict(zip("ABCD", opts)),
                    "answer": ans,
                    "explanation": exp,
                }
                for q, opts, ans, exp
                in FALLBACK_MCQ[topic][:count]
            ]
        else:
            with st.spinner(
                f"Generating exactly {count} unique questions..."
            ):
                qs, err = generate_questions(
                    topic,
                    qtype,
                    difficulty,
                    count,
                )

        if qs:
            test = {
                "topic": topic,
                "qtype": qtype,
                "difficulty": difficulty,
                "questions": qs,
                "started_at": datetime.now().timestamp(),
                "deadline": datetime.now().timestamp()
                + max(300, count * 60),
                "submitted": False,
                "answers": {},
            }

            st.session_state.practice_test = test

            record_anticheat(
                user["id"],
                "Practice",
                "TEST_STARTED",
                f"{count} questions | {qtype} | "
                f"{topic} | {difficulty}",
            )
            st.rerun()

        else:
            st.error(
                err
                or "Could not generate the requested assessment."
            )

    st.info(
        "Select your settings and click Generate Practice."
    )


else:
    test = st.session_state.practice_test

    if not test["submitted"]:
        st_autorefresh(
            interval=1000,
            key="practice_clock",
        )

        remaining = max(
            0,
            int(
                test["deadline"]
                - datetime.now().timestamp()
            ),
        )

        minutes, seconds = divmod(remaining, 60)

        st.metric(
            "⏱️ Time remaining",
            f"{minutes:02d}:{seconds:02d}",
        )

        if remaining <= 0:
            record_anticheat(
                user["id"],
                "Practice",
                "TIMEOUT",
                "Automatic submission",
            )
            grade_test(test)
            st.rerun()

        st.progress(
            0,
            text=(
                f"{len(test['questions'])} questions • "
                f"{test['qtype']} • "
                f"{test['difficulty']}"
            ),
        )

        st.warning(
            "🔒 Correct answers and explanations "
            "are not shown during the assessment."
        )

        components.html(
            """
            <div id="ac" style="font-family:Arial;
            padding:10px;border:1px solid #555;
            border-radius:8px">
            <b>Anti-cheat protection active</b>
            <div id="msg">
            Stay on this assessment tab. Switching
            tabs/windows may be recorded by the browser.
            </div></div>
            <script>
            let v=0;
            document.addEventListener("visibilitychange",()=>{
              if(document.hidden){
                v++;
                document.getElementById("msg").innerText =
                "⚠️ Tab/window change detected. " +
                "Violation count: "+v;
              }
            });
            document.addEventListener("contextmenu",
              e=>e.preventDefault());
            document.addEventListener("copy",
              e=>e.preventDefault());
            document.addEventListener("cut",
              e=>e.preventDefault());
            </script>
            """,
            height=70,
        )

        for i, question in enumerate(
            test["questions"]
        ):
            st.markdown(
                f"### Question {i + 1} of "
                f"{len(test['questions'])}"
            )
            st.write(question["question"])

            if test["qtype"] == "MCQ":
                opts = question.get("options", {})
                answer = st.radio(
                    "Select one",
                    list(opts),
                    format_func=lambda k, opts=opts:
                        f"{k}. {opts[k]}",
                    key=f"p_{i}",
                    index=None,
                )

            elif test["qtype"] == "MSQ":
                opts = question.get("options", {})
                answer = st.multiselect(
                    "Select all that apply",
                    list(opts),
                    format_func=lambda k, opts=opts:
                        f"{k}. {opts[k]}",
                    key=f"p_{i}",
                )

            elif test["qtype"] == "True / False":
                answer = st.radio(
                    "Choose",
                    ["True", "False"],
                    key=f"p_{i}",
                    index=None,
                )

            elif test["qtype"] == "Numerical":
                answer = st.number_input(
                    "Your answer",
                    key=f"p_{i}",
                    value=0.0,
                )

            elif test["qtype"] == "Coding":
                st.caption(
                    "Input: "
                    + question.get(
                        "input_format",
                        "See problem",
                    )
                    + " | Output: "
                    + question.get(
                        "output_format",
                        "See problem",
                    )
                    + " | Constraints: "
                    + question.get(
                        "constraints",
                        "See problem",
                    )
                )
                answer = st.text_area(
                    "Your solution / approach",
                    key=f"p_{i}",
                    height=150,
                )

            else:
                answer = st.text_area(
                    "Your answer",
                    key=f"p_{i}",
                    height=130,
                )

            test["answers"][i] = answer
            st.divider()

        if st.button(
            "✅ Submit Assessment",
            type="primary",
            use_container_width=True,
        ):
            grade_test(test)
            st.rerun()

    else:
        score, total, feedback, xp = test["result"]

        st.success(
            f"🎉 Assessment complete — "
            f"{score}/{total} • +{xp} XP"
        )

        for i, evaluation, explanation in feedback:
            st.markdown(
                f"### Question {i + 1}"
            )

            if evaluation:
                st.write(
                    f"**AI evaluation:** "
                    f"{evaluation.get('score', 0)}/"
                    f"{evaluation.get('max_score', 0)}"
                )
                st.write(
                    evaluation.get("feedback", "")
                )

                missing = evaluation.get(
                    "missing_points",
                    [],
                )
                if missing:
                    st.write(
                        "**Missing points:** "
                        + ", ".join(
                            map(str, missing)
                        )
                    )

                st.info(
                    "Reference key points: "
                    + str(explanation)
                )
            else:
                st.write(
                    "**Explanation:** "
                    + str(explanation)
                )

        if st.button(
            "🔄 Start New Practice",
            use_container_width=True,
        ):
            new_test()
            st.rerun()
