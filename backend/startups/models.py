from django.db import models

from django.db import models
from django.utils.text import slugify

class Startup(models.Model):
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(unique=True)
    website = models.URLField(blank=True)
    industry = models.CharField(max_length=200)
    headquarters = models.CharField(max_length=200, blank=True)
    description = models.TextField()
    technologies = models.JSONField(default=list, blank=True)
    source_url = models.URLField()
    source_checked_at = models.DateField()

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Founder(models.Model):
    startup = models.ForeignKey(Startup, related_name='founders', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    designation = models.CharField(max_length=200)
    biography = models.TextField(blank=True)
    professional_profile_url = models.URLField(blank=True)
    professional_email = models.EmailField(blank=True)
    email_source = models.URLField(blank=True)
    email_verification_status = models.CharField(max_length=30, default='Unknown')
    source_url = models.URLField()
    source_checked_at = models.DateField()
