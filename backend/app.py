import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from datetime import date
import json

from rozgarai.cv_parser import extract_cv_text, analyze_cv_text
from rozgarai.engine import (
    match_jobs, analyze_skill_gaps, build_learning_roadmap,
    generate_interview_questions, evaluate_answer, improve_cv,
    employer_candidate_matches, assistant_reply
)
from rozgarai.storage import load_data, save_data, add_job, add_application

st.set_page_config(page_title="RozgarAI | Career Intelligence", page_icon="🎯", layout="wide")
DATA = Path("data")
DATA.mkdir(exist_ok=True)
db = load_data()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#f7f9ff 0%,#f2f7f6 100%);}
h1,h2,h3 {font-family:'Manrope',sans-serif;color:#14213d;}
.hero {padding:1.5rem 1.8rem;border-radius:22px;background:linear-gradient(115deg,#102a43,#146c68);color:white;margin-bottom:1.2rem;}
.hero h1 {color:white;font-size:2.35rem;margin:0;}
.hero p {color:#d9f3ee;margin:.4rem 0 0 0;}
.panel {background:white;border:1px solid #e5ebf2;border-radius:16px;padding:1rem 1.1rem;}
.small-muted {color:#64748b;font-size:.9rem;}
div[data-testid="stMetric"] {background:white;padding:14px;border:1px solid #e5ebf2;border-radius:14px;}
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("## 🎯 RozgarAI")
st.sidebar.caption("Your intelligent skill & career agent")
page = st.sidebar.radio("Workspace", [
    "Overview", "My Career Profile", "Find Jobs", "Skill Gap & Roadmap",
    "Interview Coach", "Career Chat", "Employer Portal"
])
st.sidebar.divider()
st.sidebar.caption("Local-first mode · No API key required")
st.sidebar.caption("Your data is stored in this project folder.")

st.markdown('<div class="hero"><h1>RozgarAI</h1><p>Your intelligent skill-learning and employment assistant · Built for Pakistan</p></div>', unsafe_allow_html=True)

profile = db.get("profile", {})
cv = db.get("cv_analysis", {})
jobs = db.get("jobs", [])

if page == "Overview":
    st.subheader("Career command center")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Profile skills", len(profile.get("skills", [])))
    c2.metric("Available jobs", len(jobs))
    c3.metric("CV uploaded", "Yes" if cv else "No")
    c4.metric("Target role", profile.get("target_role", "Not set"))
    st.write("")
    left,right = st.columns([1.25,1])
    with left:
        st.markdown("### Your next steps")
        steps = [
            ("01","Build your profile","Add your education, target role and skills."),
            ("02","Upload your CV","Extract and review skills, projects and experience."),
            ("03","Find a match","Compare your profile against local sample vacancies."),
            ("04","Close skill gaps","Get a practical learning roadmap and prepare for interviews.")
        ]
        for n,title,desc in steps:
            st.markdown(f'<div class="panel" style="margin-bottom:10px"><b style="color:#168078">{n} · {title}</b><br><span class="small-muted">{desc}</span></div>',unsafe_allow_html=True)
    with right:
        st.markdown("### Platform modules")
        st.info("CV Analyzer · Job Matcher · Skill Gap Analyzer · Learning Roadmap · Interview Coach · Employer Matching")
        st.markdown("**Agent workflow**")
        st.caption("Each module calls a dedicated Python tool. Outputs are passed into the next module so recommendations stay connected.")
        st.success("No cloud API or API key is needed for the core application.")

elif page == "My Career Profile":
    st.subheader("Your career profile")
    with st.form("profile_form"):
        name = st.text_input("Full name", profile.get("name",""))
        email = st.text_input("Email (optional)", profile.get("email",""))
        city = st.selectbox("City", ["Multan","Lahore","Islamabad","Karachi","Faisalabad","Peshawar","Other"], index=["Multan","Lahore","Islamabad","Karachi","Faisalabad","Peshawar","Other"].index(profile.get("city","Multan")) if profile.get("city","Multan") in ["Multan","Lahore","Islamabad","Karachi","Faisalabad","Peshawar","Other"] else 0)
        education = st.text_input("Education", profile.get("education",""))
        target = st.text_input("Desired job role", profile.get("target_role","Software Developer"))
        skills_text = st.text_area("Your skills (comma-separated)", ", ".join(profile.get("skills",[])), help="Example: Python, Java, SQL, communication")
        experience = st.text_area("Experience / internships", profile.get("experience",""))
        projects = st.text_area("Projects", profile.get("projects",""))
        submitted = st.form_submit_button("Save career profile", type="primary")
    if submitted:
        profile.update({"name":name,"email":email,"city":city,"education":education,"target_role":target,
                        "skills":[x.strip() for x in skills_text.split(",") if x.strip()],
                        "experience":experience,"projects":projects})
        db["profile"] = profile
        save_data(db)
        st.success("Profile saved.")

    st.markdown("### CV analyzer")
        uploaded = st.file_uploader("Upload your CV (PDF, DOCX or TXT)", type=["pdf","txt","docx"])
    if uploaded and st.button("Analyze CV", type="primary"):
        try:
                       raw = extract_cv_text(uploaded.getvalue(), uploaded.name)
            if not raw.strip():
                raise ValueError("No text found. A scanned or image CV won't work. Upload a text PDF or TXT.")
            result = analyze_cv_text(raw)
            cv = result
            db["cv_analysis"] = result
            db["cv_text"] = raw[:30000]
            # Merge CV-extracted skills into profile without deleting manually entered skills.
            profile["skills"] = sorted(set(profile.get("skills",[]) + result.get("skills",[])))
            profile["education"] = profile.get("education") or result.get("education","")
            profile["experience"] = profile.get("experience") or result.get("experience","")
            profile["projects"] = profile.get("projects") or result.get("projects","")
            db["profile"] = profile
            save_data(db)
            st.success("CV analyzed and profile updated.")
        except Exception as e:
            st.error(f"Could not read this file: {e}")
    if cv:
        st.markdown("#### Extracted CV profile")
        a,b,c = st.columns(3)
        a.metric("Skills found",len(cv.get("skills",[])))
        b.metric("Projects found",len(cv.get("project_list",[])))
        c.metric("Experience entries",len(cv.get("experience_list",[])))
        st.write("**Skills:**",", ".join(cv.get("skills",[])) or "None detected")
        st.write("**Education:**",cv.get("education","Not detected"))
        st.write("**Projects:**",", ".join(cv.get("project_list",[])) or "Not detected")
        st.write("**Experience:**",cv.get("experience","Not detected"))
        st.markdown("#### CV improvement suggestions")
        for tip in improve_cv(cv):
            st.write("•",tip)

elif page == "Find Jobs":
    st.subheader("Find suitable opportunities")
    st.caption("The starter database contains illustrative vacancies. They are examples, not live verified openings.")
    if not profile.get("skills"):
        st.warning("Add skills in My Career Profile to receive meaningful matches.")
    results = match_jobs(profile, jobs)
    if results:
        df = pd.DataFrame([{"Role":x["title"],"Company":x["company"],"City":x["city"],"Match":x["score"],"Type":x["type"]} for x in results])
        st.plotly_chart(px.bar(df,x="Role",y="Match",color="Match",range_y=[0,100],title="Your job-match scores"),use_container_width=True)
        for item in results:
            with st.container(border=True):
                x,y = st.columns([4,1])
                x.markdown(f"### {item['title']} · {item['company']}")
                x.caption(f"{item['city']} · {item['type']} · {item.get('work_mode','On-site')}")
                x.write(item["description"])
                x.write("**Required skills:** " + ", ".join(item["required_skills"]))
                x.write("**Your matched skills:** " + (", ".join(item["matched_skills"]) or "None yet"))
                y.metric("Match",f"{item['score']}%")
                if st.button("Save this opportunity",key=f"apply_{item['id']}"):
                    add_application(db, item["id"], profile.get("name","Candidate"))
                    save_data(db)
                    st.success("Saved to your application tracker.")
    else:
        st.info("No job listings are available yet. Employers can add vacancies from Employer Portal.")

elif page == "Skill Gap & Roadmap":
    st.subheader("Skill gap analyzer & learning roadmap")
    target = st.text_input("Target role",profile.get("target_role","Software Developer"))
    skills = profile.get("skills",[])
    gaps = analyze_skill_gaps(target,skills)
    st.write("**Your current skills:**",", ".join(skills) or "Add skills in your profile.")
    st.write("**Priority skills to develop:**",", ".join(gaps) or "Your current skills cover the starter role requirements.")
    if gaps:
        roadmap = build_learning_roadmap(target,gaps)
        st.markdown("### Personalized roadmap")
        for week in roadmap:
            with st.expander(f"{week['period']} · {week['focus']}",expanded=True):
                st.write(week["tasks"])
                st.caption("Suggested free resources: " + " · ".join(week["resources"]))
        st.markdown("### Skill gap overview")
        chart = pd.DataFrame({"Skill":gaps,"Status":["Needs learning"]*len(gaps)})
        st.plotly_chart(px.bar(chart,x="Skill",y=[1]*len(gaps),color="Status",title="Skills to build"),use_container_width=True)
    else:
        st.success("No major gaps found for the selected starter role.")

elif page == "Interview Coach":
    st.subheader("Interview preparation studio")
    role = st.text_input("Interview role",profile.get("target_role","Software Developer"))
    level = st.selectbox("Level",["Internship / Entry level","Junior","Intermediate"])
    if st.button("Generate interview questions",type="primary"):
        st.session_state.interview_questions = generate_interview_questions(role,level,profile.get("skills",[]))
    questions = st.session_state.get("interview_questions",[])
    for i,q in enumerate(questions):
        st.markdown(f"**Q{i+1}. {q}**")
        answer = st.text_area("Your answer",key=f"answer_{i}")
        if st.button("Evaluate answer",key=f"eval_{i}"):
            feedback = evaluate_answer(q,answer)
            st.info(feedback)

elif page == "Career Chat":
    st.subheader("Chat with RozgarAI")
    st.caption("Ask about CVs, skills, job preparation, interviews, or career planning. Conversation context is kept for this session.")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Ask RozgarAI anything about your career...")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        answer = assistant_reply(prompt,profile,cv,jobs,st.session_state.chat_history[-8:])
        st.session_state.chat_history.append({"role":"assistant","content":answer})
        st.rerun()

elif page == "Employer Portal":
    st.subheader("Employer portal")
    st.write("Post an illustrative vacancy and review candidates whose skills match the role.")
    with st.form("job_form"):
        title = st.text_input("Job title")
        company = st.text_input("Company")
        city = st.text_input("City", "Multan")
        kind = st.selectbox("Opportunity type",["Internship","Full-time","Part-time","Remote"])
        required = st.text_input("Required skills (comma-separated)")
        description = st.text_area("Job description")
        posted = st.form_submit_button("Publish vacancy",type="primary")
    if posted:
        if title and company and required:
            add_job(db,{"title":title,"company":company,"city":city,"type":kind,
                        "required_skills":[s.strip() for s in required.split(",") if s.strip()],
                        "description":description,"work_mode":"Remote" if kind=="Remote" else "On-site"})
            save_data(db)
            st.success("Vacancy added to the local job board.")
            st.rerun()
        else:
            st.error("Please provide a job title, company and required skills.")
    st.markdown("### Candidate matching")
    candidates = db.get("candidates",[])
    candidate_profile = profile if profile else {}
    if jobs:
        chosen = st.selectbox("Select vacancy",options=[j["id"] for j in jobs],format_func=lambda i: next(j["title"]+" — "+j["company"] for j in jobs if j["id"]==i))
        selected_job = next(j for j in jobs if j["id"]==chosen)
        if profile.get("skills"):
            match = employer_candidate_matches(candidate_profile,selected_job)
            st.metric("Current profile match",f"{match['score']}%")
            st.write("Matched skills:",", ".join(match["matched_skills"]) or "None")
            st.write("Missing skills:",", ".join(match["missing_skills"]) or "None")
            st.caption("In this local demo, the job-seeker profile on this device is used as the candidate record.")
    else:
        st.info("No vacancies yet. Add one above.")

st.sidebar.divider()
st.sidebar.caption("RozgarAI prototype · Local data only · Verify vacancies independently")
