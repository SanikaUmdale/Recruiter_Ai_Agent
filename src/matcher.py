from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

COMMON_SKILLS = [
    "python","java","c++","sql","ml","machine learning","deep learning",
    "nlp","opencv","flask","django","streamlit","git","github",
    "mongodb","mysql","sqlite","pandas","numpy","tensorflow","pytorch",
    "yolo","computer vision","react","node","express","langchain"
]

def compute_ats_score(resume_text: str, jd_text: str) -> int:
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([resume_text, jd_text])
    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    return int(score * 100)

def extract_skills(text: str):
    text_lower = text.lower()
    found = []
    for s in COMMON_SKILLS:
        if s in text_lower:
            found.append(s)
    return sorted(list(set(found)))

def match_skills(resume_text: str, jd_text: str):
    resume_skills = set(extract_skills(resume_text))
    jd_skills = set(extract_skills(jd_text))
    matching = sorted(list(resume_skills.intersection(jd_skills)))
    missing = sorted(list(jd_skills.difference(resume_skills)))
    return matching, missing
