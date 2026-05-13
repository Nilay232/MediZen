from django.utils import timezone
from datetime import timedelta, datetime
from .models import MedicineSchedule, ReminderLog

def create_reminder_logs_for_schedule(schedule):
    """
    Creates ReminderLog entries for each day (or each occurrence) between start_date and end_date.
    For simplicity, assumes one dose per day at time_of_day.
    For multiple times per day, you'd iterate over frequency.
    """
    start = datetime.combine(schedule.start_date, schedule.time_of_day)
    end = datetime.combine(schedule.end_date or schedule.start_date + timedelta(days=30), schedule.time_of_day)
    
    current = start
    while current <= end:
        # Avoid duplicate if already exists
        if not ReminderLog.objects.filter(schedule=schedule, scheduled_time=current).exists():
            log = ReminderLog.objects.create(
                schedule=schedule,
                scheduled_time=current,
                status='pending'
            )
            # Schedule the notification for exactly that time
            from .tasks import send_reminder_notification
            send_reminder_notification.apply_async(args=[log.id], eta=current)
        current += timedelta(days=1)

def update_schedule_times(schedule_id, new_time_of_day):
    schedule = MedicineSchedule.objects.get(id=schedule_id)
    schedule.time_of_day = new_time_of_day
    schedule.save()
    # Delete future logs and recreate
    future_logs = schedule.reminders.filter(scheduled_time__gte=timezone.now())
    future_logs.delete()
    create_reminder_logs_for_schedule(schedule)

def pause_schedule(schedule_id):
    schedule = MedicineSchedule.objects.get(id=schedule_id)
    schedule.is_active = False
    schedule.save()
    # Cancel pending future reminders
    schedule.reminders.filter(status='pending', scheduled_time__gte=timezone.now()).update(status='missed')