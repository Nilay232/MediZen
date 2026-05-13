from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.files.base import ContentFile
from .models import Prescription, ExtractedMedicine
from .serializers import (
    ScanUploadSerializer, ConfirmMedicinesSerializer,
    PrescriptionSerializer, ExtractedMedicineSerializer
)
from .ocr import extract_medicines_from_image

class ScanPrescriptionView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ScanUploadSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = serializer.validated_data['image']
        
        # Save the uploaded image as a Prescription record
        prescription = Prescription.objects.create(
            patient=request.user,
            image=image
        )
        
        # Run OCR
        try:
            # Reset file pointer because reading consumed it
            image.seek(0)
            medicines_data = extract_medicines_from_image(image)
        except Exception as e:
            return Response({"error": f"OCR failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Store extracted medicines temporarily (not yet confirmed)
        for med in medicines_data:
            ExtractedMedicine.objects.create(
                prescription=prescription,
                name=med['name'],
                dosage=med.get('dosage', ''),
                frequency=med.get('frequency'),
                duration_days=med.get('duration_days', 30),
                timing=med.get('timing', []),
                confirmed=False
            )
        
        # Return the medicines list for frontend editing
        med_serializer = ExtractedMedicineSerializer(prescription.medicines.all(), many=True)
        return Response({
            "prescription_id": prescription.id,
            "medicines": med_serializer.data
        }, status=status.HTTP_200_OK)

class ConfirmPrescriptionView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ConfirmMedicinesSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        prescription_id = serializer.validated_data['prescription_id']
        medicines_data = serializer.validated_data['medicines']
        
        try:
            prescription = Prescription.objects.get(id=prescription_id, patient=request.user)
        except Prescription.DoesNotExist:
            return Response({"error": "Prescription not found"}, status=status.HTTP_404_NOT_FOUND)
        
        # Update each medicine entry with user-edited data and mark confirmed
        for med_item in medicines_data:
            med_id = med_item.get('id')
            if med_id:
                try:
                    med = ExtractedMedicine.objects.get(id=med_id, prescription=prescription)
                except ExtractedMedicine.DoesNotExist:
                    continue
                med.name = med_item.get('name', med.name)
                med.dosage = med_item.get('dosage', med.dosage)
                med.frequency = med_item.get('frequency', med.frequency)
                med.duration_days = med_item.get('duration_days', med.duration_days)
                med.timing = med_item.get('timing', med.timing)
                med.confirmed = True
                med.save()
        
        prescription.is_confirmed = True
        prescription.save()
        
        # Trigger creation of MedicineSchedule entries (from reminders app)
        # We'll call a helper function to create schedules for each confirmed medicine
        from reminders.services import create_schedule_from_prescription
        for med in prescription.medicines.filter(confirmed=True):
            create_schedule_from_prescription(prescription.patient, med)
        
        return Response({"detail": "Prescription confirmed and schedules created"}, status=status.HTTP_200_OK)

class PrescriptionHistoryView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        return Prescription.objects.filter(patient=self.request.user).order_by('-created_at')