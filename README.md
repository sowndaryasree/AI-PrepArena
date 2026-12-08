# AI PrepArena

**Live Demo:** [ai-preparena.streamlit.app](https://ai-preparena.streamlit.app)

AI PrepArena is an interactive placement and technical preparation platform built for Computer Science and Engineering (CSE) students. It combines curated subject question banks with cloud-hosted LLMs and speech-to-text evaluation for adaptive learning, timed proctored assessments, study-note analysis, and voice-enabled mock interviews.

---

## Key Features

* **Dashboard & Progress Tracking:** Tracks XP, levels, daily streaks, subject-wise mastery progress, and achievement badges backed by Supabase.
* **Structured Learning:** Covers Programming (`C`, `C++`, `Java`, `Python`, `JavaScript`), Core CSE (`DSA`, `OOP`, `DBMS`, `SQL`, `Operating Systems`, `Computer Networks`), AI & Data, Web Development, and Industry tools with AI-generated lessons and quizzes.
* **Proctored Practice Arena:** Generates custom tests across `MCQ`, `MSQ`, `True / False`, `Numerical`, `Short Answer`, `2/5/10/16-Mark`, and `Coding` formats with countdown timers, hidden answers until submission, and tab-switch logging.
* **Aptitude & Daily Challenges:** Includes timed quantitative, logical, and verbal placement tests alongside a rotating 10-question daily CSE challenge.
* **AI Tutor & Study Materials:** Provides on-demand conceptual explanations and converts uploaded `PDF`, `TXT`, and `DOCX` notes into structured summaries, MCQs, or exam-style questions.
* **Voice & Text AI Mock Interview:** Supports spoken answers recorded in the browser (transcribed via Groq Whisper) and typed answers, evaluating both technical accuracy and verbal communication clarity.
* **Leaderboard & Profiles:** Features a live global XP leaderboard, friend search via PrepArena IDs (`APxxxxxx`), customizable avatars, and in-app password management.

---

## Tech Stack

* **Frontend:** Streamlit (Custom CSS, Material Icons, SVG Brand Identity)
* **AI & Speech-to-Text:** Groq Cloud API (Dynamic LLM routing + `whisper-large-v3-turbo`), local Ollama fallback
* **Backend & Auth:** Supabase (PostgreSQL, Auth, User Metadata)
* **Document Parsing:** `pypdf`, `python-docx`

---

## Project Structure

```text
AI-PrepArena/
├── app.py                  # Entry point, navigation, global CSS, and brand header
├── auth.py                 # Session state and authentication helpers
├── database.py             # Supabase client, XP/level engine, attempts, badges, and leaderboard
├── ai_utils.py             # Groq Cloud dynamic model router, Whisper transcription, and grading
├── data.py                 # Subject taxonomy, fallback MCQs, aptitude & interview banks
├── question_bank.py        # Offline curated CSE MCQ bank
├── requirements.txt        # Python dependencies
└── pages/
    ├── login.py            # Sign-in, account creation, and password reset
    ├── dashboard.py        # User metrics, skill progress bars, and recent activity
    ├── learn.py            # Topic lessons and 5-question mastery quizzes
    ├── practice.py         # Multi-format timed and proctored assessments
    ├── aptitude.py         # Timed placement aptitude tests
    ├── tutor.py            # On-demand AI concept tutor
    ├── materials.py        # PDF/TXT/DOCX note summarizer and question generator
    ├── interview.py        # Voice (microphone) and text AI mock interviews
    ├── challenges.py       # Daily 10-question CSE challenge
    ├── leaderboard.py      # Live XP rankings
    ├── friends.py          # Search and connect with peers
    └── profile.py          # Avatar customizer, display name, and password update
```

---

## Author

**Sowndarya Sree T**  
[Portfolio](https://sowndaryasree.vercel.app/) · [GitHub](https://github.com/sowndaryasree)
