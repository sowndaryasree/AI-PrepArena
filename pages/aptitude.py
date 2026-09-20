import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
from ai_utils import generate_questions
from database import record_aptitude, record_anticheat, calculate_attempt_xp
from data import APTITUDE_BANK

u = st.session_state.user
st.title("🧠 Aptitude Arena")
st.caption("Timed placement tests. Answers are hidden until submission.")


def finish(t):
    questions = t["questions"]
    score = sum(
        t["answers"].get(i) == q.get("answer")
        for i, q in enumerate(questions)
    )
    results = [
        (
            i,
            t["answers"].get(i) == q.get("answer"),
            q.get("explanation", ""),
        )
        for i, q in enumerate(questions)
    ]

    total = len(questions)
    xp = calculate_attempt_xp(score, total, base_xp=50)

    record_aptitude(
        u["id"],
        t["section"],
        t["difficulty"],
        score,
        total,
        int(datetime.now().timestamp() - t["started_at"]),
        xp,
    )
    record_anticheat(
        u["id"],
        "Aptitude",
        "TEST_SUBMITTED",
        f"{score}/{total} | XP={xp}",
    )

    t["submitted"] = True
    t["result"] = (score, results, xp)


if "apt_test" not in st.session_state:
    st.session_state.apt_test = None


if not st.session_state.apt_test:
    section = st.selectbox(
        "Section",
        [
            "Mixed",
            "Quantitative Aptitude",
            "Logical Reasoning",
            "Verbal Ability",
        ],
    )
    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"],
    )
    count = st.selectbox(
        "Number of Questions",
        [5, 10, 15, 20, 25, 50],
    )

    if st.button(
        "🚀 Start Aptitude Test",
        type="primary",
        use_container_width=True,
    ):
        qs = None
        err = None

        # Use the curated bank only when it has enough questions.
        if count <= len(APTITUDE_BANK):
            qs = APTITUDE_BANK[:count]

        if qs is None:
            qs, err = generate_questions(
                "Aptitude - " + section,
                "MCQ",
                difficulty,
                count,
            )

        if qs:
            st.session_state.apt_test = {
                "section": section,
                "difficulty": difficulty,
                "questions": qs,
                "answers": {},
                "started_at": datetime.now().timestamp(),
                "deadline": datetime.now().timestamp()
                + max(300, count * 60),
                "submitted": False,
            }
            record_anticheat(
                u["id"],
                "Aptitude",
                "TEST_STARTED",
                f"{count} | {section} | {difficulty}",
            )
            st.rerun()
        else:
            st.error(err or "Could not generate test.")


else:
    t = st.session_state.apt_test

    if not t["submitted"]:
        st_autorefresh(interval=1000, key="apt_clock")

        remaining = max(
            0,
            int(t["deadline"] - datetime.now().timestamp()),
        )
        minutes, seconds = divmod(remaining, 60)

        st.metric(
            "⏱️ Time remaining",
            f"{minutes:02d}:{seconds:02d}",
        )

        if remaining <= 0:
            finish(t)
            st.rerun()

        st.warning("🔒 Answer key is hidden until submission.")

        for i, q in enumerate(t["questions"]):
            st.markdown(
                f"### {i + 1}. {q['question']}"
            )
            opts = q["options"]

            t["answers"][i] = st.radio(
                f"Choose — Q{i + 1}",
                list(opts),
                format_func=lambda k, opts=opts: f"{k}. {opts[k]}",
                key=f"a_{i}",
                index=None,
            )
            st.divider()

        if st.button(
            "🏁 Submit Test",
            type="primary",
            use_container_width=True,
        ):
            finish(t)
            st.rerun()

    else:
        score, results, xp = t["result"]

        st.success(
            f"Completed: {score}/{len(results)} • +{xp} XP"
        )

        for i, ok, exp in results:
            st.write(
                f"**Q{i + 1}:** "
                + ("✅ Correct" if ok else "❌ Incorrect")
            )
            st.caption(exp)

        if st.button("🔄 New Test"):
            st.session_state.apt_test = None
            st.rerun()
