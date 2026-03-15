import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
DB_PATH = "data/recruiter.db"

APP_TITLE = "Recruiter AI Agent - Candidate Screening Assistant"
