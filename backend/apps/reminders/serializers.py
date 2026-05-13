from rest_framework import serializers
from .models import MedicineSchedule, ReminderLog

class MedicineScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicineSchedule
        fields = '__all__'
        read_only_fields = ('patient',)

class ReminderLogSerializer(serializers.ModelSerializer):
    medicine_name = serializers.CharField(source='schedule.medicine_name', read_only=True)
    dosage = serializers.CharField(source='schedule.dosage', read_only=True)

    class Meta:
        model = ReminderLog
        fields = ['id', 'scheduled_time', 'status', 'medicine_name', 'dosage']