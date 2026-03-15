import re
import pdfplumber
import spacy

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(uploaded_file) -> str:
    text = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text.strip()

def extract_email_phone(text: str):
    email = ""
    phone = ""

    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    if email_match:
        email = email_match.group(0)

    phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\d{10}", text.replace(" ", ""))
    if phone_match:
        phone = phone_match.group(0)

    return email, phone

def extract_name(text: str):
    doc = nlp(text[:400])
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Unknown Candidate"
