import re
from rest_framework import serializers


def validate_phone_number(value: str) -> str:
    """Normalize and validate an international or local phone number (7-15 digits)."""
    cleaned = value.strip()
    if not re.fullmatch(r'\+?\d{7,15}', cleaned):
        raise serializers.ValidationError(
            'Phone number must contain 7 to 15 digits (optional leading +).'
        )
    return cleaned
