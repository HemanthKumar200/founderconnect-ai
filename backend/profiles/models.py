from django.db import models

from django.db import models

class UserProfile(models.Model):
    name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    education = models.TextField(blank=True)
    college = models.CharField(max_length=200, blank=True)
    graduation_year = models.CharField(max_length=20, blank=True)
    skills = models.JSONField(default=list, blank=True)
    experience = models.TextField(blank=True)
    projects = models.TextField(blank=True)
    interests = models.TextField(blank=True)
    preferred_roles = models.JSONField(default=list, blank=True)
    preferred_locations = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
