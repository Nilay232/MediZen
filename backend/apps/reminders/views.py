from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import MedicineSchedule, ReminderLog
from .serializers import MedicineScheduleSerializer, ReminderLogSerializer
from .tasks import handle_taken_action, handle_snooze_action
from django.utils import timezone

class UpcomingRemindersView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReminderLogSerializer

    def get_queryset(self):
        user = self.request.user
        now = timezone.now()
        # Next 24 hours
        end = now + timezone.timedelta(hours=24)
        return ReminderLog.objects.filter(
            schedule__patient=user,
            status='pending',
            scheduled_time__gte=now,
            scheduled_time__lte=end
        ).order_by('scheduled_time')

class MarkTakenView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, log_id):
        # Optionally receive image data as base64 or file upload
        image = request.FILES.get('image')
        handle_taken_action.delay(log_id, image)
        return Response({"detail": "Marked taken, waiting for caregiver verification"})

class SnoozeView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, log_id):
        minutes = request.data.get('minutes', 15)
        handle_snooze_action.delay(log_id, minutes)
        return Response({"detail": f"Snoozed for {minutes} minutes"})