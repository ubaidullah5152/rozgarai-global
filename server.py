"""RozgarAI web app backend. Run: python server.py"""
import base64
import os
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel

from rozgarai import engine
from rozgarai.agent import run_agent, run_tool
from rozgarai.cv_parser import extract_cv_text, analyze_cv_text
from rozgarai.llm import LLMError, list_models
from rozgarai.storage import load_data, save_data, add_job
from rozgarai.websearch import web_search

env_file = Path(__file__).parent / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = line.partition("=")
        value = value.strip().strip("\"'")
        if sep and value and not name.strip().startswith("#"):
            os.environ[name.strip()] = value

app = FastAPI(title="RozgarAI")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

class Chat(BaseModel):
    history: list[dict]

class CV(BaseModel):
    name: str
    data: str

def offline(text, db):
    words = {"naukri": "job", "nokri": "job", "kaam": "job", "seekh": "what should i learn"}
    text = text.lower()
    text += " " + " ".join(v for k, v in words.items() if k in text)
    return engine.assistant_reply(text, db["profile"], db["cv_analysis"], db["jobs"], [])

def smart(history, key):
    provider = "Groq" if key else "Ollama (local, no key)"
    key = key or "ollama"
    skip = ("whisper", "tts", "guard", "embed", "orpheus", "compound", "safeguard")
    models = [m for m in list_models(provider, key) if not any(s in m.lower() for s in skip)]
    models.sort(key=lambda m: not any(s in m for s in ("llama-3.3", "gpt-oss", "qwen")))
    error = LLMError("No chat model found")
    for model in models[:3]:
        try:
            answer, used = run_agent(history, load_data(), provider, key, model)
            return {"answer": answer, "mode": model, "tools": used}
        except LLMError as exc:
            error = exc
    raise error

@app.post("/api/chat")
def chat(body: Chat, x_api_key: str = Header("")):
    history = [{"role": m["role"], "content": str(m["content"])} for m in body.history
               if m.get("role") in ("user", "assistant")]
    if not history:
        raise HTTPException(400, "Empty message")
    key = x_api_key.strip() or os.getenv("GROQ_API_KEY", "")
    try:
        return smart(history, key)
    except LLMError as exc:
        return {"answer": offline(history[-1]["content"], load_data()), "mode": "Basic mode", "tools": [],
                "warning": str(exc)[:200] if key else ""}

@app.get("/api/status")
def status():
    try:
        list_models("Groq", os.getenv("GROQ_API_KEY", ""))
        groq = "connected"
    except LLMError as exc:
        groq = str(exc)[:150] if os.getenv("GROQ_API_KEY") else "key missing"
    return {"groq": groq, "tavily": "connected" if "results" in web_search("jobs in Pakistan") else "not working"}

@app.get("/api/state")
def state():
    db = load_data()
    return {"profile": db["profile"], "jobs": engine.match_jobs(db["profile"], db["jobs"])}

@app.post("/api/profile")
def profile(body: dict):
    db = load_data()
    for k in ("name", "city", "education", "target_role"):
        db["profile"][k] = str(body.get(k, "")).strip()
    db["profile"]["skills"] = [s.strip() for s in str(body.get("skills", "")).split(",") if s.strip()]
    save_data(db)
    return state()

@app.post("/api/cv")
def cv(body: CV):
    try:
        text = extract_cv_text(base64.b64decode(body.data), body.name)
    except Exception as exc:
        raise HTTPException(400, f"Could not read this file: {exc}")
    if not text.strip():
        raise HTTPException(400, "No text found. Scanned image PDFs are not supported.")
    db = load_data()
    result = analyze_cv_text(text)
    db["cv_analysis"], db["cv_text"] = result, text[:30000]
    have = {s.lower(): s for s in result["skills"] + db["profile"].get("skills", [])}
    db["profile"]["skills"] = list(have.values())
    save_data(db)
    return {"skills": result["skills"], "tips": engine.improve_cv(result)}

@app.get("/api/roadmap")
def roadmap(role: str):
    return run_tool("skill_gaps", {"role": role}, load_data())

@app.get("/api/interview")
def interview(role: str):
    skills = load_data()["profile"].get("skills", [])
    return engine.generate_interview_questions(role, "Entry level", skills)

@app.post("/api/evaluate")
def evaluate(body: dict):
    return {"feedback": engine.evaluate_answer(str(body.get("question", "")), str(body.get("answer", "")))}

@app.post("/api/jobs")
def new_job(body: dict):
    job = {k: str(body.get(k, "")).strip() for k in ("title", "company", "city", "description")}
    skills = [s.strip() for s in str(body.get("skills", "")).split(",") if s.strip()]
    if not (job["title"] and job["company"] and skills):
        raise HTTPException(400, "Title, company and skills are required")
    db = load_data()
    add_job(db, {**job, "required_skills": skills, "type": "Full-time", "work_mode": "On-site"})
    save_data(db)
    return state()

@app.post("/api/save/{job_id}")
def save(job_id: str):
    return run_tool("save_job", {"job_id": job_id}, load_data())

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent.parent / "frontend" / "index.html")

if __name__ == "__main__":
    import uvicorn
    os.chdir(Path(__file__).parent)
    uvicorn.run(app, host="127.0.0.1", port=8000)
