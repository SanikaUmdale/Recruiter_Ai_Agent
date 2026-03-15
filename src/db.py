import sqlite3
from src.config import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER,
        name TEXT,
        email TEXT,
        phone TEXT,
        resume_text TEXT,
        fit_score INTEGER,
        matching_skills TEXT,
        missing_skills TEXT,
        decision TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(job_id) REFERENCES jobs(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER,
        interview_date TEXT,
        interview_time TEXT,
        mode TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(candidate_id) REFERENCES candidates(id)
    )
    """)

    conn.commit()
    conn.close()

def insert_job(title: str, description: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO jobs(title, description) VALUES (?, ?)", (title, description))
    conn.commit()
    job_id = cur.lastrowid
    conn.close()
    return job_id

def get_jobs():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, created_at FROM jobs ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

def insert_candidate(job_id, name, email, phone, resume_text, fit_score, matching_skills, missing_skills, decision):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO candidates(job_id, name, email, phone, resume_text, fit_score,
    matching_skills, missing_skills, decision)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (job_id, name, email, phone, resume_text, fit_score,
          matching_skills, missing_skills, decision))
    conn.commit()
    cid = cur.lastrowid
    conn.close()
    return cid

def get_candidates_for_job(job_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT id, name, email, phone, fit_score, matching_skills, missing_skills, decision, created_at
    FROM candidates WHERE job_id = ? ORDER BY fit_score DESC
    """, (job_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_candidate_detail(candidate_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT id, job_id, name, email, phone, resume_text, fit_score,
           matching_skills, missing_skills, decision, created_at
    FROM candidates WHERE id = ?
    """, (candidate_id,))
    row = cur.fetchone()
    conn.close()
    return row

def schedule_interview(candidate_id, date, time, mode, notes=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO interviews(candidate_id, interview_date, interview_time, mode, notes)
    VALUES (?, ?, ?, ?, ?)
    """, (candidate_id, date, time, mode, notes))
    conn.commit()
    conn.close()

def get_interviews(candidate_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT interview_date, interview_time, mode, notes, created_at
    FROM interviews WHERE candidate_id = ?
    ORDER BY id DESC
    """, (candidate_id,))
    rows = cur.fetchall()
    conn.close()
    return rows
