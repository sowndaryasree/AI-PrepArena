import streamlit as st
from pathlib import Path
from pypdf import PdfReader
from ai_utils import ask_ai, clean_ai_error

if "user" not in st.session_state:
    st.warning("Please sign in first.")
    st.stop()

st.title("AI Study Materials")
st.caption("Upload notes and use Cloud AI to summarize and generate study questions.")

f = st.file_uploader(
    "Upload PDF, TXT or DOCX",
    type=["pdf", "txt", "docx"],
    help="Processed in this session; not automatically uploaded to Supabase.",
)

if f:
    try:
        suf = Path(f.name).suffix.lower()
        if suf == ".pdf":
            text = "\n".join((p.extract_text() or "") for p in PdfReader(f).pages)
        elif suf == ".txt":
            text = f.getvalue().decode("utf-8", "ignore")
        else:
            from docx import Document
            text = "\n".join(p.text for p in Document(f).paragraphs)

        if not text.strip():
            st.warning("No readable text was found.")
            st.stop()

        st.success(f"Loaded: {f.name}")
        st.caption(f"Extracted approximately {len(text):,} characters.")

        with st.expander("Preview Notes"):
            st.text_area("Preview", text[:8000], height=220, label_visibility="collapsed")

        action = st.selectbox(
            "AI Task",
            ["Summarize", "Generate MCQ", "Generate Exam Questions", "Explain Difficult Parts"],
        )

        if st.button("Run AI", icon=":material/auto_awesome:", type="primary", use_container_width=True):
            src = text[:11000]
            prompts = {
                "Summarize": f"Summarize ONLY these notes with headings, definitions, examples and exam points. Do not invent facts.\nNOTES:\n{src}",
                "Generate MCQ": f"Create 10 MCQs using ONLY these notes. Show all questions first, then answer key and short explanations.\nNOTES:\n{src}",
                "Generate Exam Questions": f"Create 2-mark, 5-mark, 10-mark and 16-mark questions using ONLY these notes, with concise answer points.\nNOTES:\n{src}",
                "Explain Difficult Parts": f"Identify difficult concepts in these notes and explain them simply with examples. Stay grounded in the notes.\nNOTES:\n{src}",
            }
            with st.spinner("AI is processing your notes..."):
                result = ask_ai(prompts[action], 0.3)
            if clean_ai_error(result):
                st.error(result.replace("AI_ERROR::", ""))
            else:
                st.markdown(result)
    except Exception as e:
        st.error(f"Could not read the file: {e}")