from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import ReminderLog, MedicineSchedule
from notifications.services import send_push_notification
from adherence.models import AdherenceLog, VerificationRequest  # will be created later
from accounts.models import User

@shared_task
def check_due_reminders():
    """Called by Celery beat every minute."""
    now = timezone.now()
    # Find reminder logs that are pending and scheduled_time <= now
    due_logs = ReminderLog.objects.filter(
        status='pending',
        scheduled_time__lte=now
    ).select_related('schedule__patient')
    
    for log in due_logs:
        send_reminder_notification.delay(log.id)

@shared_task
def send_reminder_notification(reminder_log_id):
    try:
        log = ReminderLog.objects.get(id=reminder_log_id)
    except ReminderLog.DoesNotExist:
        return
    
    if log.status != 'pending':
        return
    
    patient = log.schedule.patient
    medicine = log.schedule.medicine_name
    dosage = log.schedule.dosage
    
    # Send push to patient
    send_push_notification(
        user_id=patient.id,
        title=f"💊 Time for {medicine}",
        body=f"{dosage} - Tap to confirm",
        data={
            'type': 'dose_reminder',
            'reminder_log_id': log.id,
            'schedule_id': log.schedule.id
        }
    )
    
    # Also notify all caregivers linked to this patient
    from care_links.models import CaregiverLink  # assuming that model exists
    links = CaregiverLink.objects.filter(patient=patient, is_active=True)
    for link in links:
        send_push_notification(
            user_id=link.caregiver.id,
            title=f"Reminder for {patient.get_full_name()}",
            body=f"{medicine} {dosage} is due now",
            data={
                'type': 'caregiver_reminder',
                'patient_id': patient.id,
                'reminder_log_id': log.id
            }
        )

@shared_task
def schedule_future_reminders(schedule_id):
    """Create ReminderLog entries for a MedicineSchedule for its entire duration."""
    from .services import create_reminder_logs_for_schedule
    schedule = MedicineSchedule.objects.get(id=schedule_id)
    create_reminder_logs_for_schedule(schedule)

@shared_task
def handle_taken_action(reminder_log_id, image_path=None):
    """
    Called when patient marks 'Taken'.
    - Creates AdherenceLog (pending verification)
    - Notifies caregivers to verify.
    """
    from adherence.models import AdherenceLog, VerificationRequest
    log = ReminderLog.objects.get(id=reminder_log_id)
    if log.status != 'pending':
        return
    
    log.status = 'taken'
    log.taken_time = timezone.now()
    log.save()
    
    # Create adherence log entry
    adherence = AdherenceLog.objects.create(
        patient=log.schedule.patient,
        medicine_schedule=log.schedule,
        scheduled_time=log.scheduled_time,
        taken_time=log.taken_time,
        status='pending',  # pending caregiver verification
        verification_image=image_path
    )
    
    # Notify all caregivers to verify
    from care_links.models import CaregiverLink
    links = CaregiverLink.objects.filter(patient=log.schedule.patient, is_active=True)
    for link in links:
        VerificationRequest.objects.create(
            log=adherence,
            caregiver=link.caregiver,
            status='pending'
        )
        send_push_notification(
            user_id=link.caregiver.id,
            title=f"Verification required for {log.schedule.patient.get_full_name()}",
            body=f"{log.schedule.medicine_name} taken – please verify",
            data={
                'type': 'verification_request',
                'adherence_log_id': adherence.id
            }
        )
    
    # Optionally: schedule next reminder if frequency allows
    # (handled by the next day's schedule already created)

@shared_task
def handle_snooze_action(reminder_log_id, snooze_minutes=15):
    log = ReminderLog.objects.get(id=reminder_log_id)
    if log.status != 'pending':
        return
    
    new_time = timezone.now() + timedelta(minutes=snooze_minutes)
    log.scheduled_time = new_time
    log.snooze_count += 1
    log.last_snoozed_at = timezone.now()
    log.save()
    
    # Reschedule the reminder notification for the new time
    send_reminder_notification.apply_async(args=[log.id], eta=new_time)
    
    # Notify patient that reminder is snoozed
    send_push_notification(
        user_id=log.schedule.patient.id,
        title="Reminder snoozed",
        body=f"We'll remind you again at {new_time.strftime('%I:%M %p')}",
        data={'type': 'snooze_confirmation'}
    )