from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MedicineSchedule
from .services import create_reminder_logs_for_schedule

@receiver(post_save, sender=MedicineSchedule)
def schedule_reminders_on_creation(sender, instance, created, **kwargs):
    if created:
        create_reminder_logs_for_schedule(instance)