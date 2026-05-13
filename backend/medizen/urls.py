from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    # other apps will be added later
path('api/prescriptions/', include('prescriptions.urls')),
path('api/ai/', include('ai_assistant.urls')),
path('api/reminders/', include('reminders.urls')),
]