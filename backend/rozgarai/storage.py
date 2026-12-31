import json
from pathlib import Path
from uuid import uuid4

DB_PATH = Path("data/rozgarai_data.json")

SEED_JOBS = [
    {"id":"sample-1","title":"Python Developer Intern","company":"TechStart Pakistan","city":"Lahore","type":"Internship","work_mode":"Hybrid","required_skills":["python","sql","git","oop"],"description":"Entry-level internship working on Python applications and database-backed features."},
    {"id":"sample-2","title":"Frontend Developer Intern","company":"PixelCraft Studio","city":"Multan","type":"Internship","work_mode":"On-site","required_skills":["html","css","javascript","react","git"],"description":"Build responsive interfaces and collaborate with a small product team."},
    {"id":"sample-3","title":"Junior Data Analyst","company":"Insight Analytics","city":"Islamabad","type":"Full-time","work_mode":"Hybrid","required_skills":["sql","python","pandas","data analysis","power bi"],"description":"Prepare datasets, create reports and communicate business insights."},
    {"id":"sample-4","title":"Java Software Developer","company":"CodeBridge","city":"Karachi","type":"Full-time","work_mode":"Remote","required_skills":["java","oop","data structures","algorithms","git"],"description":"Contribute to backend services and maintain Java applications."},
    {"id":"sample-5","title":"AI/ML Trainee","company":"FutureLabs","city":"Remote","type":"Internship","work_mode":"Remote","required_skills":["python","machine learning","pandas","numpy","sql"],"description":"Learn model development, data preparation and evaluation with mentorship."}
]

def load_data():
    DB_PATH.parent.mkdir(exist_ok=True)
    if DB_PATH.exists():
        try:
            data=json.loads(DB_PATH.read_text(encoding="utf-8"))
        except Exception:
            data={}
    else:
        data={}
    data.setdefault("profile",{})
    data.setdefault("cv_analysis",{})
    data.setdefault("applications",[])
    data.setdefault("jobs",SEED_JOBS.copy())
    data.setdefault("candidates",[])
    return data

def save_data(data):
    DB_PATH.parent.mkdir(exist_ok=True)
    DB_PATH.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")

def add_job(data, job):
    job["id"]=str(uuid4())[:8]
    data.setdefault("jobs",[]).append(job)

def add_application(data, job_id, candidate):
    entry={"job_id":job_id,"candidate":candidate}
    if entry not in data.setdefault("applications",[]): data["applications"].append(entry)
