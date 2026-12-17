from rest_framework import serializers

from config.validators import validate_phone_number
from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer for Doctor CRUD operations with input validation."""

    class Meta:
        model = Doctor
        fields = (
            'id',
            'name',
            'specialization',
            'email',
            'phone',
            'experience_years',
            'created_by',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')

    def validate_email(self, value):
        email = value.strip().lower()
        queryset = Doctor.objects.filter(email=email)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('A doctor with this email already exists.')
        return email

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_experience_years(self, value):
        if value < 0 or value > 80:
            raise serializers.ValidationError('Experience years must be between 0 and 80.')
        return value
