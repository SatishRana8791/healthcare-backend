from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from doctors.models import Doctor
from patients.models import Patient
from .models import PatientDoctorMapping

User = get_user_model()


class MappingAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email='usera@example.com',
            name='User A',
            password='StrongPassword123!',
        )
        self.user_b = User.objects.create_user(
            email='userb@example.com',
            name='User B',
            password='StrongPassword123!',
        )
        self.patient_a = Patient.objects.create(
            name='Patient A',
            age=35,
            gender='Male',
            phone='+919876543210',
            created_by=self.user_a,
        )
        self.patient_b = Patient.objects.create(
            name='Patient B',
            age=42,
            gender='Female',
            phone='+919876543211',
            created_by=self.user_b,
        )
        self.doctor = Doctor.objects.create(
            name='Dr. Vikram',
            specialization='Neurology',
            email='vikram@hospital.com',
            phone='+919833333333',
            experience_years=12,
            created_by=self.user_a,
        )

    def test_unauthenticated_access_rejected(self):
        self.assertEqual(
            self.client.get('/api/mappings/').status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_create_list_get_by_patient_and_delete_mapping(self):
        self.client.force_authenticate(user=self.user_a)

        # Assign doctor to patient
        create_res = self.client.post(
            '/api/mappings/',
            {'patient': self.patient_a.id, 'doctor': self.doctor.id, 'notes': 'Follow-up'},
            format='json',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        mapping_id = create_res.data['id']
        self.assertEqual(create_res.data['doctor_details']['name'], 'Dr. Vikram')

        # Duplicate mapping rejected
        dup_res = self.client.post(
            '/api/mappings/',
            {'patient': self.patient_a.id, 'doctor': self.doctor.id},
            format='json',
        )
        self.assertEqual(dup_res.status_code, status.HTTP_400_BAD_REQUEST)

        # List all mappings
        list_res = self.client.get('/api/mappings/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        # Get doctors assigned to specific patient
        by_patient_res = self.client.get(f'/api/mappings/{self.patient_a.id}/')
        self.assertEqual(by_patient_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(by_patient_res.data), 1)
        self.assertEqual(by_patient_res.data[0]['doctor'], self.doctor.id)

        # Delete mapping by mapping id
        del_res = self.client.delete(f'/api/mappings/{mapping_id}/')
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PatientDoctorMapping.objects.filter(pk=mapping_id).exists())

    def test_cannot_assign_or_view_or_delete_other_users_patient_mapping(self):
        mapping = PatientDoctorMapping.objects.create(
            patient=self.patient_a,
            doctor=self.doctor,
            assigned_by=self.user_a,
        )

        self.client.force_authenticate(user=self.user_b)
        self.assertEqual(
            self.client.post(
                '/api/mappings/',
                {'patient': self.patient_a.id, 'doctor': self.doctor.id},
                format='json',
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.get(f'/api/mappings/{self.patient_a.id}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.delete(f'/api/mappings/{mapping.id}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )
