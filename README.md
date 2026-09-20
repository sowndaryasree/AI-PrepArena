# 🎮 AI PrepArena

AI PrepArena is a Streamlit-based placement-preparation platform using **Supabase** for real student accounts/progress and **Ollama** for local AI features.

## Included modules

- 🔐 Sign up / sign in / logout
- 🏠 Real dashboard with XP, level, streak, questions and activity
- 📚 Learn with AI lessons and quizzes
- 📝 Practice Arena with MCQ, MSQ, True/False, Numerical, descriptive and coding-style questions
- 🧠 Timed Aptitude Arena
- 🤖 Local AI Tutor
- 📄 PDF/TXT/DOCX study-material analysis
- 🎤 AI Mock Interview with answer evaluation
- 🏆 Daily Challenge
- 🥇 Real Supabase leaderboard
- 👥 Friends/search
- 👤 Profile, badges and activity history
- 📈 Supabase-backed progress and XP
- 🔒 Browser-level assessment deterrents and anti-cheat event logging

## Architecture

```text
Streamlit UI
    │
    ├── Supabase Auth ──> real accounts
    ├── Supabase DB ────> profiles / attempts / progress / friends / badges
    └── Ollama ─────────> local AI tutor / lessons / interview / evaluation
```

## Requirements

- Python 3.10+ recommended
- Ollama installed and running
- `qwen3:4b-instruct` available locally
- Supabase project with the AI PrepArena tables/RLS created in the Supabase SQL Editor

## Configuration

Create a `.env` file in the project root:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_publishable_key
```

Do **not** put a Supabase service-role/secret key in this project.

The final project package intentionally does not include a real `.env` file. Keep your existing local `.env`.

## Install and run

```powershell
py -3.14 -m pip install -r requirements.txt
ollama list
py -3.14 -m streamlit run app.py
```

If the model is missing:

```powershell
ollama pull qwen3:4b-instruct
```

## Important

The project has been designed as a college/demo placement platform. Browser anti-cheat features are deterrents, not a guaranteed secure examination system. A high-security exam platform would require stronger server-side controls.

## Project status

The supplied source tree has been syntax-checked with Python compilation. Runtime testing still depends on the local machine having the listed Python packages, Ollama service, and Supabase configuration available.
