# import streamlit as st
# import pandas as pd

# from src.email_service import send_email
# from src.config import APP_TITLE
# from src.db import (
#     init_db, insert_job, get_jobs,
#     insert_candidate, get_candidates_for_job,
#     get_candidate_detail, schedule_interview, get_interviews
# )
# from src.resume_parser import extract_text_from_pdf, extract_email_phone, extract_name
# from src.matcher import compute_ats_score, match_skills
# from src.agent import recruiter_reasoning, generate_interview_questions, draft_interview_email

# init_db()

# st.set_page_config(page_title=APP_TITLE, layout="wide")
# st.title("🤖 " + APP_TITLE)

# # Sidebar Navigation
# menu = st.sidebar.radio("Navigation", ["Create Job", "Upload Resumes", "Dashboard"])

# # ----------------- CREATE JOB -----------------
# if menu == "Create Job":
#     st.subheader("📌 Create Job Posting")
#     title = st.text_input("Job Title")
#     description = st.text_area("Job Description", height=200)

#     if st.button("Save Job"):
#         if not title.strip() or not description.strip():
#             st.error("Title and Description required!")
#         else:
#             job_id = insert_job(title, description)
#             st.success(f"✅ Job created successfully! Job ID = {job_id}")

# # ----------------- UPLOAD RESUMES -----------------
# elif menu == "Upload Resumes":
#     st.subheader("📄 Upload Candidate Resumes")

#     jobs = get_jobs()
#     if not jobs:
#         st.warning("⚠️ Please create a job first.")
#         st.stop()

#     job_options = {f"{j[1]} (Job ID: {j[0]})": j for j in jobs}
#     selected_job = st.selectbox("Select Job", list(job_options.keys()))
#     job_id = job_options[selected_job][0]
#     job_desc = job_options[selected_job][2]

#     uploaded_files = st.file_uploader("Upload PDF Resumes", type=["pdf"], accept_multiple_files=True)

#     if st.button("Run Screening"):
#         if not uploaded_files:
#             st.error("Upload at least one resume.")
#             st.stop()

#         st.info("⏳ Screening candidates...")

#         for file in uploaded_files:
#             resume_text = extract_text_from_pdf(file)
#             email, phone = extract_email_phone(resume_text)
#             name = extract_name(resume_text)

#             ats_score = compute_ats_score(resume_text, job_desc)
#             matching, missing = match_skills(resume_text, job_desc)

#             # Agent reasoning (optional)
#             # reasoning = recruiter_reasoning(resume_text, job_desc)

#             # decision based on ATS score (baseline)
#             if ats_score >= 70:
#                 decision = "Shortlist"
#             elif ats_score >= 50:
#                 decision = "Maybe"
#             else:
#                 decision = "Reject"

#             insert_candidate(
#                 job_id=job_id,
#                 name=name,
#                 email=email,
#                 phone=phone,
#                 resume_text=resume_text,
#                 fit_score=ats_score,
#                 matching_skills=", ".join(matching),
#                 missing_skills=", ".join(missing),
#                 decision=decision
#             )

#         st.success("✅ Screening completed and saved to dashboard!")

# # ----------------- DASHBOARD -----------------
# elif menu == "Dashboard":
#     st.subheader("📊 Candidate Dashboard")

#     jobs = get_jobs()
#     if not jobs:
#         st.warning("⚠️ No jobs found.")
#         st.stop()

#     job_options = {f"{j[1]} (Job ID: {j[0]})": j for j in jobs}
#     selected_job = st.selectbox("Select Job", list(job_options.keys()))
#     job_id = job_options[selected_job][0]
#     job_desc = job_options[selected_job][2]

#     candidates = get_candidates_for_job(job_id)

#     if not candidates:
#         st.info("No candidates screened for this job yet.")
#         st.stop()

#     df = pd.DataFrame(candidates, columns=[
#         "candidate_id", "name", "email", "phone",
#         "fit_score", "matching_skills", "missing_skills",
#         "decision", "created_at"
#     ])

#     st.write("### 🏆 Ranked Candidates")
#     st.dataframe(
#         df[["candidate_id", "name", "fit_score", "decision", "missing_skills"]],
#         use_container_width=True
#     )

#     selected_candidate_id = st.selectbox("Select Candidate ID", df["candidate_id"].tolist())

#     detail = get_candidate_detail(selected_candidate_id)
#     interviews = get_interviews(selected_candidate_id)

#     if detail is None:
#         st.warning("Select a valid candidate.")
#         st.stop()

#     # ---------------- Candidate Details ----------------
#     st.write("## 👤 Candidate Details")
#     col1, col2 = st.columns(2)

#     with col1:
#         st.write(f"**Name:** {detail[2]}")
#         st.write(f"**Email:** {detail[3]}")
#         st.write(f"**Phone:** {detail[4]}")
#         st.metric("Fit Score (ATS)", detail[6])
#         st.write(f"✅ Matching Skills: {detail[7]}")
#         st.write(f"❌ Missing Skills: {detail[8]}")
#         st.write(f"📌 Decision: {detail[9]}")

#     with col2:
#         st.write("### 🧠 Generate Interview Questions")
#         if st.button("Generate Questions"):
#             qs = generate_interview_questions(detail[5], job_desc)
#             st.text_area("Interview Questions", qs, height=250)

#     # ---------------- Interview Scheduling ----------------
#     st.write("## 📅 Interview Scheduling")
#     date = st.date_input("Interview Date")
#     time = st.time_input("Interview Time")
#     mode = st.selectbox("Mode", ["Google Meet", "Zoom", "Phone Call", "In-Person"])
#     notes = st.text_area("Notes (Optional)", "")

#     if st.button("Schedule Interview"):
#         schedule_interview(selected_candidate_id, str(date), str(time), mode, notes)
#         st.success("✅ Interview scheduled successfully!")

#     if interviews:
#         st.write("### ✅ Scheduled Interviews")
#         st.table(pd.DataFrame(interviews, columns=["Date", "Time", "Mode", "Notes", "Created At"]))

#     # ---------------- Email Draft + Send ----------------
#     st.write("## ✉️ Interview Email Draft")

#     if st.button("Generate Email Draft"):
#         email_text = draft_interview_email(detail[2], str(date), str(time), mode)
#         st.session_state["email_draft"] = email_text

#     email_draft = st.session_state.get("email_draft", "")
#     st.text_area("Email Draft", email_draft, height=250)

#     st.write("### ✅ Send Email Directly")

#     default_subject = f"Interview Scheduled - {detail[2]}" if detail[2] else "Interview Scheduled"
#     subject = st.text_input("Email Subject", default_subject)

#     receiver_email = st.text_input("Receiver Email", detail[3] if detail[3] else "")

#     if st.button("📨 Send Email"):
#         if not receiver_email.strip():
#             st.error("Candidate email is missing!")
#         elif not email_draft.strip():
#             st.error("Generate email draft first!")
#         else:
#             try:
#                 send_email(receiver_email, subject, email_draft)
#                 st.success(f"✅ Email sent successfully to {receiver_email}")
#             except Exception as e:
#                 st.error(f"❌ Failed to send email: {e}")






















import streamlit as st
import pandas as pd

from src.email_service import send_email
from src.config import APP_TITLE
from src.db import (
    init_db, insert_job, get_jobs,
    insert_candidate, get_candidates_for_job,
    get_candidate_detail, schedule_interview, get_interviews
)
from src.resume_parser import extract_text_from_pdf, extract_email_phone, extract_name
from src.matcher import compute_ats_score, match_skills
from src.agent import recruiter_reasoning, generate_interview_questions, draft_interview_email

init_db()

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title("🤖 " + APP_TITLE)

# Sidebar Navigation
menu = st.sidebar.radio("Navigation", ["Create Job", "Upload Resumes", "Dashboard"])

# ----------------- CREATE JOB -----------------
if menu == "Create Job":
    st.subheader("📌 Create Job Posting")
    title = st.text_input("Job Title")
    description = st.text_area("Job Description", height=200)

    if st.button("Save Job"):
        if not title.strip() or not description.strip():
            st.error("Title and Description required!")
        else:
            job_id = insert_job(title, description)
            st.success(f"✅ Job created successfully! Job ID = {job_id}")

# ----------------- UPLOAD RESUMES -----------------
elif menu == "Upload Resumes":
    st.subheader("📄 Upload Candidate Resumes")

    jobs = get_jobs()
    if not jobs:
        st.warning("⚠️ Please create a job first.")
        st.stop()

    job_options = {f"{j[1]} (Job ID: {j[0]})": j for j in jobs}
    selected_job = st.selectbox("Select Job", list(job_options.keys()))
    job_id = job_options[selected_job][0]
    job_desc = job_options[selected_job][2]

    uploaded_files = st.file_uploader("Upload PDF Resumes", type=["pdf"], accept_multiple_files=True)

    if st.button("Run Screening"):
        if not uploaded_files:
            st.error("Upload at least one resume.")
            st.stop()

        st.info("⏳ Screening candidates...")

        for file in uploaded_files:
            resume_text = extract_text_from_pdf(file)
            email, phone = extract_email_phone(resume_text)
            name = extract_name(resume_text)

            ats_score = compute_ats_score(resume_text, job_desc)
            matching, missing = match_skills(resume_text, job_desc)

            # ✅ IMPORTANT: Avoid Gemini calls here (free quota gets exhausted quickly)
            # reasoning = recruiter_reasoning(resume_text, job_desc)

            # decision based on ATS score (baseline)
            if ats_score >= 70:
                decision = "Shortlist"
            elif ats_score >= 50:
                decision = "Maybe"
            else:
                decision = "Reject"

            insert_candidate(
                job_id=job_id,
                name=name,
                email=email,
                phone=phone,
                resume_text=resume_text,
                fit_score=ats_score,
                matching_skills=", ".join(matching),
                missing_skills=", ".join(missing),
                decision=decision
            )

        st.success("✅ Screening completed and saved to dashboard!")

# ----------------- DASHBOARD -----------------
elif menu == "Dashboard":
    st.subheader("📊 Candidate Dashboard")

    jobs = get_jobs()
    if not jobs:
        st.warning("⚠️ No jobs found.")
        st.stop()

    job_options = {f"{j[1]} (Job ID: {j[0]})": j for j in jobs}
    selected_job = st.selectbox("Select Job", list(job_options.keys()))
    job_id = job_options[selected_job][0]
    job_desc = job_options[selected_job][2]

    candidates = get_candidates_for_job(job_id)

    if not candidates:
        st.info("No candidates screened for this job yet.")
        st.stop()

    df = pd.DataFrame(candidates, columns=[
        "candidate_id", "name", "email", "phone",
        "fit_score", "matching_skills", "missing_skills",
        "decision", "created_at"
    ])

    st.write("### 🏆 Ranked Candidates")
    st.dataframe(
        df[["candidate_id", "name", "fit_score", "decision", "missing_skills"]],
        width="stretch"
        # use_container_width=True
    )

    selected_candidate_id = st.selectbox("Select Candidate ID", df["candidate_id"].tolist())

    detail = get_candidate_detail(selected_candidate_id)
    interviews = get_interviews(selected_candidate_id)

    if detail is None:
        st.warning("Select a valid candidate.")
        st.stop()

    # ---------------- Candidate Details ----------------
    st.write("## 👤 Candidate Details")
    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Name:** {detail[2]}")
        st.write(f"**Email:** {detail[3]}")
        st.write(f"**Phone:** {detail[4]}")
        st.metric("Fit Score (ATS)", detail[6])
        st.write(f"✅ Matching Skills: {detail[7]}")
        st.write(f"❌ Missing Skills: {detail[8]}")
        st.write(f"📌 Decision: {detail[9]}")

    with col2:
        st.write("### 🧠 Generate Interview Questions")

        q_key = f"questions_{selected_candidate_id}"

        if st.button("Generate Questions"):
            if q_key not in st.session_state:
                st.session_state[q_key] = generate_interview_questions(detail[5], job_desc)

        qs = st.session_state.get(q_key, "")

        if isinstance(qs, list):
          qs = qs[0]["text"]

        st.markdown("### Interview Questions")
        st.markdown(qs)

    # ---------------- Interview Scheduling ----------------
    st.write("## 📅 Interview Scheduling")
    date = st.date_input("Interview Date")
    time = st.time_input("Interview Time")
    mode = st.selectbox("Mode", ["Google Meet", "Zoom", "Phone Call", "In-Person"])
    notes = st.text_area("Notes (Optional)", "")

    if st.button("Schedule Interview"):
        schedule_interview(selected_candidate_id, str(date), str(time), mode, notes)
        st.success("✅ Interview scheduled successfully!")

    if interviews:
        st.write("### ✅ Scheduled Interviews")
        st.table(pd.DataFrame(interviews, columns=["Date", "Time", "Mode", "Notes", "Created At"]))

    # ---------------- Email Draft + Send ----------------
    st.write("## ✉️ Interview Email Draft")

    email_key = f"email_draft_{selected_candidate_id}"

    if st.button("Generate Email Draft"):
        st.session_state[email_key] = draft_interview_email(detail[2], str(date), str(time), mode)

    email_draft = st.session_state.get(email_key, "")

    # If AI returned list format
    if isinstance(email_draft, list):
        email_draft = email_draft[0]["text"]

    # Fix newline formatting
    if isinstance(email_draft, str):
        email_draft = email_draft.replace("\\n", "\n")

    st.markdown("### 📄 Email Preview")
    st.markdown(email_draft)

    edited_email = st.text_area("✏️ Edit Email Before Sending", email_draft, height=200)

    st.write("### ✅ Send Email Directly")

    default_subject = f"Interview Scheduled - {detail[2]}" if detail[2] else "Interview Scheduled"
    subject = st.text_input("Email Subject", default_subject)

    receiver_email = st.text_input("Receiver Email", detail[3] if detail[3] else "")

    if st.button("📨 Send Email"):
        if not receiver_email.strip():
            st.error("Candidate email is missing!")
        elif not email_draft.strip():
            st.error("Generate email draft first!")
        else:
            try:
                send_email(receiver_email, subject, edited_email)
                st.success(f"✅ Email sent successfully to {receiver_email}")
            except Exception as e:
                st.error(f"❌ Failed to send email: {e}")
