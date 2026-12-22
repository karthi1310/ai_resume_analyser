from django.urls import path
from .views import AnalyzeResumeView, HistoryView, DetailView, InterviewView, ReportView
urlpatterns = [
    path("analyze/", AnalyzeResumeView.as_view()),
    path("history/", HistoryView.as_view()),
    path("<int:pk>/", DetailView.as_view()),
    path("<int:pk>/interview/", InterviewView.as_view()),
    path("<int:pk>/report/", ReportView.as_view()),
]
