import re
from io import BytesIO

def extract_cv_text(data: bytes, filename: str) -> str:
    suffix = filename.lower().rsplit(".",1)[-1]
    if suffix == "txt":
        return data.decode("utf-8", errors="ignore")
            if suffix == "docx":
        import zipfile
        import xml.etree.ElementTree as ET
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(BytesIO(data)) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        return "\n".join("".join(t.text or "" for t in p.iter(ns + "t"))
                         for p in root.iter(ns + "p"))
    if suffix == "pdf":
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("Install PyMuPDF using: pip install -r requirements.txt") from exc
        doc = fitz.open(stream=data, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    raise ValueError("Only PDF and TXT files are supported.")

SKILL_VOCAB = [
    "python","java","javascript","typescript","c++","c#","sql","mysql","postgresql",
    "html","css","react","node.js","flask","django","fastapi","streamlit","machine learning",
    "deep learning","data analysis","pandas","numpy","power bi","tableau","git","github",
    "docker","aws","azure","linux","communication","teamwork","problem solving",
    "data structures","algorithms","oop","rest api","supabase","firebase"
]

def analyze_cv_text(text: str) -> dict:
    clean = re.sub(r"\s+", " ", text).strip()
    low = clean.lower()
    skills = sorted({s for s in SKILL_VOCAB if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9+#])", low)})
    sections = {}
    for key, patterns in {
        "education": ["education","academic background","qualification"],
        "experience": ["experience","employment","internship","work history"],
        "projects": ["projects","personal projects","academic projects"]
    }.items():
        positions = [low.find(p) for p in patterns if low.find(p) >= 0]
        sections[key] = clean[min(positions):min(positions)+900] if positions else ""
    projects = []
    if sections["projects"]:
        projects = [x.strip(" •-") for x in re.split(r"[.;]\s+", sections["projects"]) if len(x.strip()) > 18][:8]
    return {
        "skills": skills,
        "education": sections["education"][:500],
        "experience": sections["experience"][:700],
        "projects": sections["projects"][:700],
        "project_list": projects,
        "experience_list": [sections["experience"]] if sections["experience"] else [],
        "text_length": len(clean)
    }
