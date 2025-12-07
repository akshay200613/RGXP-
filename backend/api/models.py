from django.db import models

class Settings(models.Model):
    character = models.CharField(max_length=50, default="FRIEND")
    mood = models.CharField(max_length=50, default="NEUTRAL")
    activity = models.CharField(max_length=50, default="IDLE") # e.g., Listening, Thinking, Speaking
    pending_input = models.TextField(blank=True, null=True) # Input from Web Interface
    last_user_input = models.TextField(blank=True, null=True)
    last_ai_response = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.character} ({self.mood}) - {self.activity}"

    @classmethod
    def get_settings(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
