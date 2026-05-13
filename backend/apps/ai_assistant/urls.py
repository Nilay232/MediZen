from django.urls import path
from .views import StreamChatView

urlpatterns = [
    path('chat/stream/', StreamChatView.as_view(), name='chat_stream'),
]