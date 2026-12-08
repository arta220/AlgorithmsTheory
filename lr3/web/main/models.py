from django.db import models

class Credentials(models.Model):
    website = models.URLField(default="", blank=True)
    login = models.CharField(max_length=20, blank=True)
    password = models.CharField(max_length=20)

class ActivityLog(models.Model):
    time = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=20)
    record_id = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ['-id']