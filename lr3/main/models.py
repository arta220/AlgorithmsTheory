from django.db import models

class Credentials(models.Model):
    website = models.URLField(default="", blank = True)
    login = models.CharField(max_length=20, blank=True)
    password = models.CharField(max_length=20)


