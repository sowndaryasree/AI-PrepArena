import streamlit as st
from datetime import date
from database import (
    record_challenge,
    record_anticheat,
    calculate_attempt_xp,
)
from question_bank import BANK

u = st.session_state.user

st.title("🏆 Daily Challenge")
st.caption(
    "10 questions. Answers appear only after submission."
)

today = str(date.today())

if st.session_state.get("challenge_date") != today:
    st.session_state.challenge_date = today
    st.session_state.challenge = None


if not st.session_state.get("challenge"):
    if st.button(
        "🔥 Start Today's Challenge",
        type="primary",
        use_container_width=True,
    ):
        bank = []

        for subject, items in BANK.items():
            for q, opts, ans, exp in items:
                bank.append(
                    {
                        "question": q,
                        "options": dict(zip("ABCD", opts)),
                        "answer": ans,
                        "explanation": exp,
                        "subject": subject,
                    }
                )

        if len(bank) < 10:
            st.error(
                "The question bank does not contain enough "
                "questions for today's challenge."
            )
            st.stop()

        start = (date.today().toordinal() * 7) % (
            len(bank) - 9
        )
        questions = bank[start : start + 10]

        st.session_state.challenge = {
            "questions": questions,
            "answers": {},
            "done": False,
        }

        record_anticheat(
            u["id"],
            "Challenge",
            "CHALLENGE_STARTED",
            "10 questions",
        )
        st.rerun()


else:
    t = st.session_state.challenge

    if not t.get("done"):
        st.warning(
            "🔒 Correct answers and explanations are hidden "
            "until submission."
        )

        for i, q in enumerate(t["questions"]):
            st.markdown(
                f"### {i + 1}. {q['question']}"
            )
            opts = q["options"]

            t["answers"][i] = st.radio(
                f"Choose — Q{i + 1}",
                list(opts),
                format_func=lambda k, opts=opts: f"{k}. {opts[k]}",
                key=f"c_{i}",
                index=None,
            )
            st.divider()

        if st.button(
            "🏁 Submit Challenge",
            type="primary",
            use_container_width=True,
        ):
            score = sum(
                t["answers"].get(i) == q.get("answer")
                for i, q in enumerate(t["questions"])
            )
            total = len(t["questions"])
            xp = calculate_attempt_xp(
                score,
                total,
                base_xp=100,
            )

            record_challenge(
                u["id"],
                date.today(),
                score,
                total,
                xp,
            )
            record_anticheat(
                u["id"],
                "Challenge",
                "CHALLENGE_SUBMITTED",
                f"{score}/{total} | XP={xp}",
            )

            t["done"] = True
            t["score"] = score
            t["xp"] = xp
            st.rerun()

    else:
        score = t["score"]
        total = len(t["questions"])
        xp = t.get("xp", 0)

        st.success(
            f"Challenge complete: {score}/{total} • +{xp} XP"
        )

        for i, q in enumerate(t["questions"]):
            st.write(
                f"**Q{i + 1}:** Correct answer — "
                f"`{q.get('answer')}`"
            )
            st.caption(q.get("explanation", ""))

        if st.button("🔄 Start Fresh Challenge"):
            st.session_state.challenge = None
            st.rerun()
