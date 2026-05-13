from django.urls import path
from .views import UpcomingRemindersView, MarkTakenView, SnoozeView

urlpatterns = [
    path('upcoming/', UpcomingRemindersView.as_view(), name='upcoming_reminders'),
    path('taken/<int:log_id>/', MarkTakenView.as_view(), name='mark_taken'),
    path('snooze/<int:log_id>/', SnoozeView.as_view(), name='snooze'),
]