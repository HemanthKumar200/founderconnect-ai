from django.db import models

from django.db import models
from profiles.models import UserProfile
from startups.models import Founder

class Outreach(models.Model):
    STATUSES = [('Draft','Draft'),('Ready','Ready'),('Test Sent','Test Sent'),('Contacted','Contacted'),('Replied','Replied'),('Follow-up','Follow-up'),('Archived','Archived')]
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='outreach')
    founder = models.ForeignKey(Founder, on_delete=models.CASCADE, related_name='outreach')
    subject = models.CharField(max_length=300)
    email_body = models.TextField()
    status = models.CharField(max_length=20, choices=STATUSES, default='Draft')
    match_score = models.IntegerField(default=0)
    test_recipient = models.EmailField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
