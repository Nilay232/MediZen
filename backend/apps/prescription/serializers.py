from rest_framework import serializers
from .models import Prescription, ExtractedMedicine

class ExtractedMedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedMedicine
        fields = ['id', 'name', 'dosage', 'frequency', 'duration_days', 'timing', 'confirmed']

class PrescriptionSerializer(serializers.ModelSerializer):
    medicines = ExtractedMedicineSerializer(many=True, read_only=True)

    class Meta:
        model = Prescription
        fields = ['id', 'patient', 'image', 'extracted_text', 'created_at', 'is_confirmed', 'medicines']
        read_only_fields = ['patient', 'created_at']

class ScanUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()

class ConfirmMedicinesSerializer(serializers.Serializer):
    prescription_id = serializers.IntegerField()
    medicines = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField(allow_null=True, required=False)
        )
    )
    # each medicine dict contains: name, dosage, frequency, duration_days, timing (list)