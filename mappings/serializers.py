from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from doctors.models import Doctor
from patients.models import Patient
from .models import PatientDoctorMapping


class PatientSummarySerializer(serializers.ModelSerializer):
    """Compact read-only patient representation nested in mapping responses."""

    class Meta:
        model = Patient
        fields = ('id', 'name', 'age', 'gender', 'phone')


class DoctorSummarySerializer(serializers.ModelSerializer):
    """Compact read-only doctor representation nested in mapping responses."""

    class Meta:
        model = Doctor
        fields = ('id', 'name', 'specialization', 'email', 'phone', 'experience_years')


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    """Serializer for assigning doctors to patients and viewing assignments."""

    patient_details = PatientSummarySerializer(source='patient', read_only=True)
    doctor_details = DoctorSummarySerializer(source='doctor', read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = (
            'id',
            'patient',
            'patient_details',
            'doctor',
            'doctor_details',
            'assigned_by',
            'notes',
            'created_at',
        )
        read_only_fields = ('id', 'assigned_by', 'created_at')

    def validate_patient(self, patient):
        request = self.context.get('request')
        if request and patient.created_by != request.user:
            raise PermissionDenied('You can only assign doctors to your own patients.')
        return patient

    def validate(self, attrs):
        patient = attrs.get('patient')
        doctor = attrs.get('doctor')
        if patient and doctor:
            if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
                raise serializers.ValidationError(
                    'This doctor is already assigned to the selected patient.'
                )
        return attrs
