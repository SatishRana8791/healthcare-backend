from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):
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
            name='Patient One',
            age=30,
            gender='Male',
            phone='+919876543210',
            address='Mumbai',
            created_by=self.user_a,
        )
        self.patient_b = Patient.objects.create(
            name='Patient Two',
            age=40,
            gender='Female',
            phone='+919876543211',
            address='Delhi',
            created_by=self.user_b,
        )

    def test_unauthenticated_access_rejected(self):
        response = self.client.get('/api/patients/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_patient_assigns_authenticated_user(self):
        self.client.force_authenticate(user=self.user_a)
        payload = {
            'name': 'New Patient',
            'age': 28,
            'gender': 'Other',
            'phone': '9876543212',
            'address': 'Pune',
            'medical_history': 'None',
            'created_by': self.user_b.id,
        }
        response = self.client.post('/api/patients/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['created_by'], self.user_a.id)

    def test_list_patients_only_returns_own_records(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get('/api/patients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.patient_a.id)

    def test_idor_protection_prevents_accessing_other_users_patient(self):
        self.client.force_authenticate(user=self.user_a)
        self.assertEqual(
            self.client.get(f'/api/patients/{self.patient_b.id}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.put(
                f'/api/patients/{self.patient_b.id}/',
                {'name': 'Hacked', 'age': 20, 'gender': 'Male', 'phone': '1234567'},
                format='json',
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.delete(f'/api/patients/{self.patient_b.id}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_invalid_age_and_phone_rejected(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.post(
            '/api/patients/',
            {'name': 'Invalid', 'age': 200, 'gender': 'Male', 'phone': 'abc'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', response.data)
        self.assertIn('phone', response.data)

    def test_update_and_delete_own_patient(self):
        self.client.force_authenticate(user=self.user_a)
        update_res = self.client.put(
            f'/api/patients/{self.patient_a.id}/',
            {
                'name': 'Patient One Updated',
                'age': 31,
                'gender': 'Male',
                'phone': '+919876543210',
                'address': 'Mumbai',
                'medical_history': 'Asthma',
            },
            format='json',
        )
        self.assertEqual(update_res.status_code, status.HTTP_200_OK)
        self.assertEqual(update_res.data['name'], 'Patient One Updated')

        delete_res = self.client.delete(f'/api/patients/{self.patient_a.id}/')
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
