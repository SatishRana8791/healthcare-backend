from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Doctor

User = get_user_model()


class DoctorAPITests(APITestCase):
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
        self.doctor_a = Doctor.objects.create(
            name='Meera Nair',
            specialization='Cardiology',
            email='meera@hospital.com',
            phone='+919811111111',
            experience_years=10,
            created_by=self.user_a,
        )

    def test_unauthenticated_access_rejected(self):
        response = self.client.get('/api/doctors/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_and_list_doctors(self):
        self.client.force_authenticate(user=self.user_b)
        create_res = self.client.post(
            '/api/doctors/',
            {
                'name': 'Arjun Rao',
                'specialization': 'Dermatology',
                'email': 'Arjun@Hospital.com',
                'phone': '+919822222222',
                'experience_years': 6,
            },
            format='json',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_res.data['email'], 'arjun@hospital.com')

        list_res = self.client.get('/api/doctors/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 2)

    def test_update_own_doctor_keeping_same_email_succeeds(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.put(
            f'/api/doctors/{self.doctor_a.id}/',
            {
                'name': 'Meera Nair',
                'specialization': 'Interventional Cardiology',
                'email': 'meera@hospital.com',
                'phone': '+919811111119',
                'experience_years': 11,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['specialization'], 'Interventional Cardiology')

    def test_non_creator_can_view_but_cannot_modify_doctor(self):
        self.client.force_authenticate(user=self.user_b)
        self.assertEqual(
            self.client.get(f'/api/doctors/{self.doctor_a.id}/').status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.delete(f'/api/doctors/{self.doctor_a.id}/').status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_delete_own_doctor(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.delete(f'/api/doctors/{self.doctor_a.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
