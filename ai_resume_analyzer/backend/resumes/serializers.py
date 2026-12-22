from rest_framework import serializers
from .models import ResumeAnalysis
class ResumeAnalysisSerializer(serializers.ModelSerializer):
    score = serializers.SerializerMethodField()
    class Meta:
        model = ResumeAnalysis
        fields = ("id", "original_filename", "job_description", "result", "score", "created_at")
    def get_score(self, obj):
        return obj.result.get("ats_score", 0)
