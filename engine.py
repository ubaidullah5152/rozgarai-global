from difflib import SequenceMatcher
import re

ROLE_SKILLS = {
    "software developer": ["python","java","data structures","algorithms","oop","git","sql","rest api"],
    "python developer": ["python","oop","git","sql","rest api","flask"],
    "web developer": ["html","css","javascript","react","sql","git","rest api"],
    "frontend developer": ["html","css","javascript","react","git"],
    "data analyst": ["sql","python","pandas","numpy","data analysis","power bi","statistics"],
    "machine learning engineer": ["python","machine learning","pandas","numpy","sql","deep learning","git"],
    "android developer": ["java","kotlin","oop","git","rest api","sql"],
    "ui ux designer": ["figma","user research","wireframing","communication"]
}

def _norm(items):
    return {str(x).strip().lower() for x in items if str(x).strip()}

def required_for_role(role):
    role = (role or "software developer").lower()
    for key, skills in ROLE_SKILLS.items():
        if key in role or SequenceMatcher(None,key,role).ratio() > .78:
            return skills
    return ROLE_SKILLS["software developer"]

def match_jobs(profile, jobs):
    user = _norm(profile.get("skills",[]))
    results = []
    for job in jobs:
        req = _norm(job.get("required_skills",[]))
        matched = sorted(user & req)
        missing = sorted(req - user)
        score = round(100*len(matched)/max(1,len(req)))
        results.append({**job,"score":score,"matched_skills":matched,"missing_skills":missing})
    return sorted(results,key=lambda x:x["score"],reverse=True)

def analyze_skill_gaps(role, skills):
    return sorted(set(required_for_role(role)) - _norm(skills))

def build_learning_roadmap(role, gaps):
    resources = {
        "python":["Python for Everybody — freeCodeCamp","Official Python tutorial"],
        "java":["W3Schools Java","Java documentation"],
        "sql":["SQLBolt","Mode SQL tutorial"],
        "git":["GitHub Skills","Pro Git book"],
        "html":["MDN HTML guide","freeCodeCamp responsive web design"],
        "css":["MDN CSS guide","freeCodeCamp"],
        "javascript":["JavaScript.info","MDN JavaScript"],
        "react":["React official Learn section","freeCodeCamp React"],
        "pandas":["Kaggle Pandas course","pandas getting-started guide"],
        "numpy":["NumPy quickstart","Kaggle Python"],
        "machine learning":["Google Machine Learning Crash Course","Kaggle Learn"],
        "data analysis":["Kaggle Learn","Microsoft Learn"],
        "power bi":["Microsoft Learn Power BI","Power BI guided learning"],
        "algorithms":["VisuAlgo","OpenDSA"],
        "data structures":["VisuAlgo","GeeksforGeeks DSA"],
        "oop":["University of Helsinki Java MOOC","W3Schools OOP"],
        "rest api":["MDN HTTP","Postman Learning Center"],
        "flask":["Flask official tutorial","freeCodeCamp Flask"],
        "communication":["Toastmasters resources","Practice mock presentations"]
    }
    weeks=[]
    for start in range(0,len(gaps),2):
        chunk=gaps[start:start+2]
        weeks.append({
            "period":f"Week {start//2+1}",
            "focus":", ".join(s.title() for s in chunk),
            "tasks":"Learn the fundamentals, complete guided exercises, then build one small feature that demonstrates the skill. Add your work to GitHub and write a short README.",
            "resources":[r for s in chunk for r in resources.get(s,["Search for a beginner course and official documentation"])][:4]
        })
    return weeks

def generate_interview_questions(role, level, skills):
    base = [
        f"Tell me about yourself and why you are interested in the {role} role.",
        f"Describe a project where you used {skills[0] if skills else 'a technical skill'}. What problem did it solve?",
        "Tell me about a technical challenge you faced and how you solved it.",
        "How do you learn a new tool or technology when you have no prior experience?",
        "Describe a time you received feedback and how you acted on it."
    ]
    technical = [
        f"Explain one important concept in {s} and give a practical example."
        for s in skills[:3]
    ]
    return base + technical

def evaluate_answer(question, answer):
    if len(answer.strip()) < 35:
        return "Your answer is too short to assess. Try using this structure: context → what you did → result → what you learned. Include one specific example."
    words=len(answer.split())
    has_example=any(w in answer.lower() for w in ["for example","such as","project","when i","because"])
    has_result=any(w in answer.lower() for w in ["result","improved","reduced","completed","learned","achieved"])
    score=55 + min(20,words//8) + (15 if has_example else 0) + (10 if has_result else 0)
    score=min(100,score)
    return f"Practice score: {score}/100. " + ("Good use of an example. " if has_example else "Add a concrete example. ") + ("You mention an outcome. " if has_result else "Explain the result or what you learned. ") + "Keep the answer focused and connect it to the role."

def improve_cv(cv):
    tips=[]
    if len(cv.get("skills",[])) < 4: tips.append("Add a clearly labeled technical-skills section using accurate keywords from the job description.")
    if not cv.get("education"): tips.append("Add your degree, university, expected/award date, and relevant coursework.")
    if not cv.get("projects"): tips.append("Include 2–3 projects with technologies, your contribution, and measurable outcomes.")
    if not cv.get("experience"): tips.append("If you have no formal experience, include internships, volunteering, coursework, or team projects.")
    tips += ["Use action verbs and quantify results where truthful (e.g., reduced processing time by 20%).",
             "Keep formatting consistent and proofread dates, links, spelling, and contact details."]
    return tips

def employer_candidate_matches(profile, job):
    user=_norm(profile.get("skills",[])); req=_norm(job.get("required_skills",[]))
    matched=sorted(user&req); missing=sorted(req-user)
    return {"score":round(100*len(matched)/max(1,len(req))),"matched_skills":matched,"missing_skills":missing}

def assistant_reply(prompt, profile, cv, jobs, history):
    p=prompt.lower()
    skills=profile.get("skills",[])
    role=profile.get("target_role","Software Developer")
    if any(x in p for x in ["skill gap","missing skill","what should i learn"]):
        gaps=analyze_skill_gaps(role,skills)
        return f"For your target role **{role}**, your current profile lists: {', '.join(skills) or 'no skills yet'}. The main skills to build are: **{', '.join(gaps) or 'none from the starter checklist'}**. Open Skill Gap & Roadmap for a week-by-week plan."
    if any(x in p for x in ["job","internship","vacancy"]):
        matches=match_jobs(profile,jobs)[:3]
        if not matches: return "Add your skills in My Career Profile, then check Find Jobs. The included listings are sample opportunities rather than live vacancies."
        return "Here are your strongest local matches:\n\n"+"\n".join(f"- **{m['title']}** at {m['company']} — {m['score']}% skills match." for m in matches)
    if any(x in p for x in ["cv","resume"]):
        if not cv: return "Upload your CV in My Career Profile. I can then extract skills, education, projects and experience and suggest improvements."
        return f"Your CV scan detected **{len(cv.get('skills',[]))} skills**: {', '.join(cv.get('skills',[])) or 'none detected'}. Review the extracted sections in My Career Profile and use the improvement suggestions."
    if any(x in p for x in ["interview","question"]):
        return f"For a {role} interview, start with a 60-second introduction, then prepare one project story using Situation → Task → Action → Result. Open Interview Coach to generate practice questions and feedback."
    return f"I'm RozgarAI, your career assistant. Your target role is **{role}** and your profile currently lists **{len(skills)} skills**. I can help with CV analysis, job matching, skill gaps, learning roadmaps and interview practice. Ask a focused question or open the relevant module."
