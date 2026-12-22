# AI Resume Analyzer

A full-stack web application that analyzes resumes using AI. Upload a resume, compare it with a job description, and get an ATS score with skill-gap insights and improvement suggestions.

## Features
- Resume upload and parsing (PDF/DOCX)
- ATS score calculation
- Skill extraction and skill-gap analysis
- Job description matching
- AI-powered improvement suggestions using Google Gemini
- User authentication
- Dashboard with analysis history

## Tech Stack
- **Frontend:** React (Vite)
- **Backend:** Django, Django REST Framework
- **AI:** Google Gemini API
- **Database:** SQLite / Mysql
- **Auth:** JWT

## Project Structure
    ai_resume_analyser/
    ├── backend/    Django + DRF + Gemini
    └── frontend/   React + Vite

## How to Run

### 1. Clone
    git clone <your-repo-url>
    cd AI_Resume_Analyzer_Full_Stack

### 2. Backend
    cd ai_resume_analyser/backend
    pip install -r requirements.txt

Create a `.env` file in the backend folder (see `.env.example`):
    GEMINI_API_KEY=your_key_here

    python manage.py migrate
    python manage.py runserver

### 3. Frontend
Open a new terminal:
    cd ai_resume_analyser/frontend
    npm install
    npm run dev

Then open http://localhost:5173

## Author
Karthick