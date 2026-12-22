import json, os, re
from wsgiref import types
from google.genai import types
from google import genai
from pypdf import PdfReader

def extract_pdf_text(uploaded_file):
    try:
        reader = PdfReader(uploaded_file)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:
        raise ValueError("Could not read this PDF. Please upload a valid, text-based PDF.") from exc
    if not text.strip():
        raise ValueError("No readable text found. This may be a scanned PDF; OCR is not enabled.")
    return text[:45000]

def analyze_with_gemini(resume_text, job_description=""):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini API key is missing. Add GEMINI_API_KEY to backend/.env.")
    client = genai.Client(api_key=api_key)
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    prompt = f"Analyze this resume:\n{resume_text}\n\nJob Description:\n{job_description}\n\nReturn ONLY JSON with ats_score, job_match_score, strengths, weaknesses, technical_skills, missing_skills, improvement_suggestions, summary"
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    raw = (response.text or "").strip()
    raw = re.sub(r"^(?:json)?\s*|\s*$", "", raw, flags=re.I)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini returned an unreadable response. Please retry.") from exc
    data["ats_score"] = max(0, min(100, int(data.get("ats_score", 0))))
    data["job_match_score"] = max(0, min(100, int(data.get("job_match_score", 0))))
    for key in ("strengths", "weaknesses", "technical_skills", "missing_skills", "improvement_suggestions"):
        if not isinstance(data.get(key), list):
            data[key] = []
    return data

def generate_interview_questions(resume_text, job_description=""):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini API key is missing. Add GEMINI_API_KEY to backend/.env.")
    client = genai.Client(api_key=api_key)
    prompt = f"Create 10 tailored interview questions with short answer guidance based on this resume and job description. Return JSON array of objects with question and answer_guidance. Resume: {resume_text[:16000]} Job: {job_description[:8000]}"
    response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt)
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (response.text or "").strip(), flags=re.I)
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else data.get("questions", [])
    except Exception:
        return [{"question": line.strip("- •0123456789. "), "answer_guidance": "Prepare a concise example from your experience."}
                for line in (response.text or "").splitlines() if line.strip()][:10]
