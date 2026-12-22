# AI Resume Analyzer — Django + React + MySQL + Gemini

A full-stack resume analysis application with JWT authentication, PDF upload, Gemini-powered feedback, job-description matching, interview-question generation, history, and downloadable PDF reports.

## Requirements
- Python 3.10+
- Node.js 18+
- MySQL 8+
- Google Gemini API key

## 1. Database
Create a MySQL database:
```sql
CREATE DATABASE resume_analyzer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 2. Backend
```bash
cd backend
python -m venv venv
# Windows PowerShell:
venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows; use cp on macOS/Linux
```
Edit `.env` with your MySQL username/password and Gemini API key. Then:
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```
Backend: http://127.0.0.1:8000

## 3. Frontend
Open a second terminal:
```bash
cd frontend
npm install
copy .env.example .env   # Windows; use cp on macOS/Linux
npm run dev
```
Frontend: http://localhost:5173

## Main features
- Register/login using JWT access and refresh tokens
- Upload PDF resumes
- Resume text extraction using pypdf
- Gemini analysis: summary, strengths, weaknesses, skills, improvement tips and ATS-style score
- Job-description match analysis
- Generate interview questions
- View analysis history
- Download an analysis report as PDF

## API endpoints
- `POST /api/auth/register/`
- `POST /api/auth/token/`
- `POST /api/auth/token/refresh/`
- `GET /api/auth/me/`
- `POST /api/resumes/analyze/` (multipart: `resume`, optional `job_description`)
- `GET /api/resumes/history/`
- `GET /api/resumes/<id>/`
- `GET /api/resumes/<id>/report/`
- `POST /api/resumes/<id>/interview/`

## Notes
- Never commit `.env` or expose your Gemini API key in React.
- The ATS-style score is an AI-generated estimate, not a guarantee of passing an employer's ATS.
- For production, configure HTTPS, secure storage, file-size limits, malware scanning, backups, and proper deployment settings.
- If Gemini is not configured, the app returns a clear configuration error; set `GEMINI_API_KEY` in backend `.env`.
