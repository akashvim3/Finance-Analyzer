"""
Tests for accounts app.
"""
import pytest
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status

User = get_user_model()


class UserModelTest(TestCase):
    """Test CustomUser model."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='TestPassword123!'
        )

    def test_user_creation(self):
        """Test user is created with correct fields."""
        self.assertTrue(self.user.email)
        self.assertTrue(self.user.username)

    def test_user_str(self):
        """Test user string representation."""
        self.assertEqual(str(self.user), self.user.email)


class UserRegistrationAPITest(APITestCase):
    """Test user registration endpoint."""

    def test_user_register(self):
        """Test user can register."""
        data = {
            'email': 'newuser@example.com',
            'username': 'newuser',
            'password': 'TestPassword123!',
            'password_confirm': 'TestPassword123!',
            'first_name': 'Test',
            'last_name': 'User'
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_login(self):
        """Test user can login."""
        User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='TestPassword123!'
        )
        data = {
            'email': 'test@example.com',
            'password': 'TestPassword123!'
        }
        response = self.client.post('/api/auth/login/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)


@pytest.mark.django_db
class TestUserProfile:
    """Test user profile functionality."""

    def test_user_profile_update(self, authenticated_client, test_user):
        """Test user can update profile."""
        data = {
            'first_name': 'Updated',
            'last_name': 'Name',
            'phone': '+1234567890',
        }
        response = authenticated_client.patch(
            f'/api/auth/profile/{test_user.id}/',
            data,
            format='json'
        )
        assert response.status_code == status.HTTP_200_OK

