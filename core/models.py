# myapp/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class AuditModel(models.Model):
    """Abstract model for audit fields."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, related_name="%(class)s_created", on_delete=models.SET_NULL, null=True, blank=True)
    updated_by = models.ForeignKey(User, related_name="%(class)s_updated", on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        abstract = True

class TextAnalysis(AuditModel):
    """Stores text analysis results."""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    text = models.TextField()
    title = models.CharField(max_length=255)
    topics = models.JSONField()    # list of topics
    sentiment = models.CharField(max_length=20)
    keywords = models.JSONField()  # list of keywords

    def __str__(self):
        return f"{self.title} ({self.id})"

