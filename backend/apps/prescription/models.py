from django.db import models
from accounts.models import User

class Prescription(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prescriptions')
    image = models.ImageField(upload_to='prescriptions/')
    extracted_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_confirmed = models.BooleanField(default=False)

class ExtractedMedicine(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='medicines')
    name = models.CharField(max_length=200)
    dosage = models.CharField(max_length=50)  # e.g., "10mg"
    frequency = models.CharField(max_length=100, blank=True, null=True)  # e.g., "Once daily"
    duration_days = models.IntegerField(default=30)
    timing = models.JSONField(default=list)  # e.g., ["Morning", "Evening"]
    confirmed = models.BooleanField(default=False)