from django.conf import settings
from django.db import models
class Analysis(models.Model):
    class Type(models.TextChoices):
        URL = "url", "URL"
        AUDIO = "audio", "Audio"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="analyses")
    analysis_type = models.CharField(max_length=12, choices=Type.choices, db_index=True)
    input_summary = models.CharField(max_length=500)
    prediction = models.CharField(max_length=100)
    risk_level = models.CharField(max_length=12)
    confidence = models.FloatField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "analysis_type", "-created_at"])]
    def __str__(self): return f"{self.get_analysis_type_display()} · {self.prediction} · {self.user}"
