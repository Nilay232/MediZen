from django.contrib import admin
from .models import MedicineSchedule, ReminderLog

@admin.register(MedicineSchedule)
class MedicineScheduleAdmin(admin.ModelAdmin):
    list_display = ('medicine_name', 'patient', 'time_of_day', 'is_active')
    list_filter = ('is_active', 'start_date')
    search_fields = ('medicine_name', 'patient__username')

@admin.register(ReminderLog)
class ReminderLogAdmin(admin.ModelAdmin):
    list_display = ('schedule', 'scheduled_time', 'status', 'taken_time')
    list_filter = ('status', 'scheduled_time')