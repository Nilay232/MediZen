from django.urls import path
from .views import ScanPrescriptionView, ConfirmPrescriptionView, PrescriptionHistoryView

urlpatterns = [
    path('scan/', ScanPrescriptionView.as_view(), name='scan_prescription'),
    path('confirm/', ConfirmPrescriptionView.as_view(), name='confirm_prescription'),
    path('history/', PrescriptionHistoryView.as_view(), name='prescription_history'),
]