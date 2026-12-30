# RozgarAI — Your Intelligent Skill Learning Agent

RozgarAI is a local-first career guidance and employment matching prototype for students, fresh graduates and job seekers in Pakistan.

## Important architecture decision

The brief mentions CrewAI/Gemini/Tavily in one section, Groq/LangChain/Supabase in another, and later explicitly says **do not require an external API**. These requirements conflict. This build prioritizes the no-external-API requirement: its career tools run locally with Python logic and do not need API keys, cloud accounts, or network access after dependencies are installed.

It is a working agent-style application with dedicated callable tools and connected outputs, but it does **not** claim to be a CrewAI LLM agent. A genuine LLM-powered CrewAI agent needs a model runtime (a hosted API or a local model such as Ollama). CrewAI has therefore not been added as a misleading dependency.

## Features

- PDF/TXT CV upload and text extraction using PyMuPDF
- Local CV skill extraction, education/experience/project section detection and improvement tips
- Job matching with transparent skill-overlap scores
- Role-based skill-gap analysis
- Multi-week learning roadmap with suggested learning resources
- Interview question generation and structured answer feedback
- Employer portal to add vacancies and compare a candidate profile
- Chat-style career assistant with session-level short-term context
- Plotly visualizations and local JSON persistence
- Sample job listings clearly marked as illustrative, not live vacancies

## Requirements

- Python 3.12 recommended
- Internet is only needed to install packages (and for the optional Google font styling); the core career logic does not call external APIs.

## Run on Windows

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Run on macOS/Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

## Project structure (now split into backend/ and frontend/, see START_HERE.md)

```text
RozgarAI/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── .gitkeep
└── rozgarai/
    ├── __init__.py
    ├── cv_parser.py
    ├── engine.py
    └── storage.py
```

## How the agent workflow connects

1. The CV parser extracts text from the uploaded document.
2. `analyze_cv_text()` creates a structured candidate profile.
3. The resulting skills are merged into the saved career profile.
4. `match_jobs()` compares those skills with job requirements and returns match scores and missing skills.
5. `analyze_skill_gaps()` compares current skills against a role-specific skill checklist.
6. `build_learning_roadmap()` turns the missing skills into weekly learning tasks and resources.
7. `generate_interview_questions()` and `evaluate_answer()` support practice and feedback.
8. Employer matching uses the same skill-overlap logic against a vacancy.

Each function is a real local tool that the Streamlit UI calls. No pretend web-search or external API calls are made.

## Data and privacy

- Profile, job listings and application tracker data are saved in `data/rozgarai_data.json` on the machine running the app.
- Do not deploy this prototype publicly with real personal data. It has no authentication, encryption, multi-user database or access control.
- Uploaded CV text is processed in memory and only the extracted summary/text is stored locally by the app.
- Add authentication, secure storage, consent, retention/deletion controls and server-side authorization before production use.

## Current limitations

- Job listings are seeded examples or employer-entered local entries; there is no live job-board integration.
- Skill extraction is keyword-based, so it can miss synonyms, infer context poorly, or detect a skill mentioned negatively.
- Match score is a transparent skill overlap, not a prediction of hiring success.
- Employer candidate search is a single-device prototype, not a real multi-company recruitment system.
- The chat assistant uses local routing/rules, not generative LLM responses.
- The learning resources are suggestions; users should verify current course availability.

## Next upgrade path

1. Add login and roles (job seeker/employer/admin).
2. Move persistence to PostgreSQL/Supabase or another secure database.
3. Add verified job feeds with source links and timestamps.
4. Add semantic CV extraction and LLM reasoning using a local model (Ollama) or a hosted model.
5. Add CrewAI with a configured LLM and explicit tools; test tool invocation and trace outputs.
6. Add candidate consent, employer access controls, audit logs and deployment secrets.
