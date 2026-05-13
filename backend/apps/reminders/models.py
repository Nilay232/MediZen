from django.db import models
from django.utils import timezone
from accounts.models import User

class MedicineSchedule(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medicine_schedules')
    medicine_name = models.CharField(max_length=200)
    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=100, default='daily')  # e.g., 'daily', 'twice_daily'
    time_of_day = models.TimeField()  # when to take, e.g., '08:00:00'
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.medicine_name} - {self.patient.username} at {self.time_of_day}"

class ReminderLog(models.Model):
    schedule = models.ForeignKey(MedicineSchedule, on_delete=models.CASCADE, related_name='reminders')
    scheduled_time = models.DateTimeField()
    taken_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('taken', 'Taken'),
        ('missed', 'Missed'),
        ('snoozed', 'Snoozed'),
        ('rejected', 'Rejected')
    ], default='pending')
    snooze_count = models.IntegerField(default=0)
    last_snoozed_at = models.DateTimeField(null=True, blank=True)
    celery_task_id = models.CharField(max_length=255, blank=True)  # to revoke if needed

    class Meta:
        indexes = [
            models.Index(fields=['scheduled_time', 'status']),
        ]

    def __str__(self):
        return f"{self.schedule.medicine_name} - {self.scheduled_time}"