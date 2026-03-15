# import os
# from langchain_google_genai import ChatGoogleGenerativeAI
# from src.config import GOOGLE_API_KEY

# # ✅ make sure env is set
# os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# llm = ChatGoogleGenerativeAI(
#     model="models/gemini-flash-latest",
#     temperature=0.3,
#     google_api_key=GOOGLE_API_KEY  # ✅ THIS FIXES IT
# )


# def recruiter_reasoning(resume_text: str, job_desc: str):
#     prompt = f"""
# You are an AI Recruiter Assistant.

# Task:
# - Evaluate resume vs job description
# - Give final decision as: Shortlist / Maybe / Reject
# - Give 3 strengths and 3 weaknesses (short points)

# Return output in this format only:
# DECISION: <Shortlist/Maybe/Reject>
# STRENGTHS:
# - ...
# - ...
# - ...
# WEAKNESSES:
# - ...
# - ...
# - ...
# REASON:
# <1-2 lines>

# Resume:
# {resume_text}

# Job Description:
# {job_desc}
# """
#     return llm.invoke(prompt).content

# def generate_interview_questions(resume_text: str, job_desc: str):
#     prompt = f"""
# Generate interview questions for candidate based on resume + job description.

# Format:
# TECHNICAL (5):
# 1.
# 2.
# 3.
# 4.
# 5.

# PROJECT (3):
# 1.
# 2.
# 3.

# HR (2):
# 1.
# 2.

# Resume:
# {resume_text}

# Job Description:
# {job_desc}
# """
#     return llm.invoke(prompt).content

# def draft_interview_email(candidate_name: str, date: str, time: str, mode: str):
#     prompt = f"""
# Write a short professional interview email.

# Candidate: {candidate_name}
# Date: {date}
# Time: {time}
# Mode: {mode}

# Include:
# - greeting
# - confirmation of interview
# - what to prepare
# - closing
# """
#     return llm.invoke(prompt).content

















import os
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from src.config import GOOGLE_API_KEY

# ✅ Ensure env key is set
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

llm = ChatGoogleGenerativeAI(
    model="models/gemini-flash-latest",
    temperature=0.2,
    google_api_key=GOOGLE_API_KEY
)

def safe_invoke(prompt: str, retry_wait=20, retries=1):
    """
    ✅ Safe Gemini call:
    - Handles 429 quota errors gracefully
    - Retries once automatically
    - Returns friendly message instead of crashing Streamlit
    """
    for attempt in range(retries + 1):
        try:
            return llm.invoke(prompt).content

        except Exception as e:
            err = str(e)

            # ✅ Quota / rate limit
            if ("RESOURCE_EXHAUSTED" in err) or ("429" in err):
                if attempt < retries:
                    time.sleep(retry_wait)
                    continue
                return (
                    "⚠️ Gemini Free-tier quota exceeded.\n"
                    "Please wait 1 minute and try again.\n"
                    "Tip: Avoid generating questions/emails repeatedly."
                )

            # ✅ Other errors (short message)
            return f"❌ Gemini Error: {e}"

    return "⚠️ Gemini failed unexpectedly. Please try again later."

def recruiter_reasoning(resume_text: str, job_desc: str):
    prompt = f"""
You are an AI Recruiter Assistant.

Task:
- Evaluate resume vs job description
- Give final decision as: Shortlist / Maybe / Reject
- Give 3 strengths and 3 weaknesses

Return output in this format only:
DECISION: <Shortlist/Maybe/Reject>
STRENGTHS:
- ...
- ...
- ...
WEAKNESSES:
- ...
- ...
- ...
REASON:
<1-2 lines>

Resume:
{resume_text[:4000]}

Job Description:
{job_desc[:2000]}
"""
    return safe_invoke(prompt)

def generate_interview_questions(resume_text: str, job_desc: str):
    prompt = f"""
Generate interview questions for candidate based on resume + job description.

Format:
TECHNICAL (5):
1.
2.
3.
4.
5.

PROJECT (3):
1.
2.
3.

HR (2):
1.
2.

Resume:
{resume_text[:4000]}

Job Description:
{job_desc[:2000]}
"""
    return safe_invoke(prompt)

def draft_interview_email(candidate_name: str, date: str, time: str, mode: str):
    prompt = f"""
Write a short professional interview email.

Candidate: {candidate_name}
Date: {date}
Time: {time}
Mode: {mode}

Include:
- greeting
- confirmation of interview
- what to prepare
- closing
"""
    return safe_invoke(prompt)
