from io import BytesIO
from django.http import FileResponse
from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from .models import ResumeAnalysis
from .serializers import ResumeAnalysisSerializer
from .services import extract_pdf_text, analyze_with_gemini, generate_interview_questions

class AnalyzeResumeView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    def post(self, request):
        upload = request.FILES.get("resume")
        if not upload:
            return Response({"error": "Please select a PDF resume."}, status=400)
        if not upload.name.lower().endswith(".pdf") or upload.content_type not in ("application/pdf", "application/octet-stream"):
            return Response({"error": "Only PDF files are supported."}, status=400)
        if upload.size > 5 * 1024 * 1024:
            return Response({"error": "Maximum PDF size is 5 MB."}, status=400)
        try:
            extracted = extract_pdf_text(upload)
            result = analyze_with_gemini(extracted, request.data.get("job_description", ""))
            upload.seek(0)
            record = ResumeAnalysis.objects.create(user=request.user, file=upload,
                original_filename=upload.name, extracted_text=extracted,
                job_description=request.data.get("job_description", ""), result=result)
            return Response(ResumeAnalysisSerializer(record).data, status=201)
        except (ValueError, RuntimeError) as exc:
            return Response({"error": str(exc)}, status=400)
            return Response({"error": "Analysis failed. Check your Gemini API key and server logs, then try again."}, status=502)

class HistoryView(generics.ListAPIView):
    serializer_class = ResumeAnalysisSerializer
    def get_queryset(self):
        return ResumeAnalysis.objects.filter(user=self.request.user)

class DetailView(generics.RetrieveAPIView):
    serializer_class = ResumeAnalysisSerializer
    def get_queryset(self):
        return ResumeAnalysis.objects.filter(user=self.request.user)

class InterviewView(APIView):
    def post(self, request, pk):
        try:
            record = ResumeAnalysis.objects.get(pk=pk, user=request.user)
            questions = generate_interview_questions(record.extracted_text, record.job_description)
            return Response({"questions": questions})
        except ResumeAnalysis.DoesNotExist:
            return Response({"error": "Analysis not found."}, status=404)
        except Exception as exc:
            return Response({"error": str(exc)}, status=400)

class ReportView(APIView):
    def get(self, request, pk):
        try:
            record = ResumeAnalysis.objects.get(pk=pk, user=request.user)
        except ResumeAnalysis.DoesNotExist:
            return Response({"error": "Analysis not found."}, status=404)
        result = record.result
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        y = height - 55
        def line(text, size=10, gap=17):
            nonlocal y
            pdf.setFont("Helvetica", size)
            words = str(text).split()
            current = ""
            for word in words:
                test = (current + " " + word).strip()
                if pdf.stringWidth(test, "Helvetica", size) > width - 100:
                    pdf.drawString(50, y, current); y -= gap; current = word
                    if y < 60: pdf.showPage(); y = height - 55
                else: current = test
            if current: pdf.drawString(50, y, current); y -= gap
            if y < 60: pdf.showPage(); y = height - 55
        line("AI RESUME ANALYSIS REPORT", 16, 28)
        line("File: " + record.original_filename)
        line("ATS-style score: " + str(result.get("ats_score", 0)) + "/100")
        for heading, key in [("Professional summary", "professional_summary"), ("Strengths", "strengths"),
                             ("Areas to improve", "weaknesses"), ("Technical skills", "technical_skills"),
                             ("Missing skills", "missing_skills"), ("Improvement tips", "improvement_tips")]:
            line(heading, 12, 20)
            value = result.get(key, "")
            if isinstance(value, list):
                for item in value: line("• " + str(item))
            else: line(value or "Not available")
        line("AI-generated guidance. Verify all suggestions before use.", 8)
        pdf.save()
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename="resume-analysis-report.pdf", content_type="application/pdf")
