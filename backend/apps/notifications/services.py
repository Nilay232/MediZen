import firebase_admin
from firebase_admin import messaging
from django.conf import settings
from accounts.models import User

def send_push_notification(user_id, title, body, data=None):
    user = User.objects.get(id=user_id)
    if not user.firebase_fcm_token:
        return
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        data=data or {},
        token=user.firebase_fcm_token,
    )
    messaging.send(message)