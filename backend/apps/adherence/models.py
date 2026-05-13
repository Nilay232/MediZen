from django.db import models
from accounts.models import User
from reminders.models import MedicineSchedule

class AdherenceLog(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine_schedule = models.ForeignKey(MedicineSchedule, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    taken_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending Verification'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], default='pending')
    verification_image = models.ImageField(upload_to='verifications/', null=True)
    verified_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

class VerificationRequest(models.Model):
    log = models.OneToOneField(AdherenceLog, on_delete=models.CASCADE)
    caregiver = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=[('pending','Pending'),('approved','Approved'),('rejected','Rejected')])
    responded_at = models.DateTimeField(null=True)

    class AdherenceLog(models.Model):
    patient = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    medicine_schedule = models.ForeignKey('reminders.MedicineSchedule', on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    taken_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[('taken','Taken'),('missed','Missed'),('rejected','Rejected')])
    verification_image = models.ImageField(upload_to='verifications/', null=True)
    verified_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)

class VerificationRequest(models.Model):
    log = models.OneToOneField(AdherenceLog, on_delete=models.CASCADE)
    caregiver = models.ForeignKey('accounts.User', on_delete=models.CASCADE, limit_choices_to={'role':'caregiver'})
    status = models.CharField(max_length=20, choices=[('pending','Pending'),('approved','Approved'),('rejected','Rejected')])
    responded_at = models.DateTimeField(null=True)