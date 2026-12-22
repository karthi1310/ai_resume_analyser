from django.contrib import admin
from .models import ResumeAnalysis
@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "original_filename", "created_at")
    search_fields = ("user__username", "original_filename")
