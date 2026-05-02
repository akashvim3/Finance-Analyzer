"""
Pytest configuration and fixtures.
"""
import os
import django
from django.conf import settings

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

import pytest
from django.test import Client
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from apps.portfolio.models import Portfolio

User = get_user_model()


@pytest.fixture
def db_setup(db):
    """Setup test database."""
    return db


@pytest.fixture
def api_client():
    """API client for testing."""
    return APIClient()


@pytest.fixture
def client():
    """Django test client."""
    return Client()


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User.objects.create_user(
        email='testuser@example.com',
        username='testuser',
        password='TestPassword123!',
        first_name='Test',
        last_name='User'
    )
    return user


@pytest.fixture
def authenticated_client(db, test_user):
    """API client with authenticated user."""
    client = APIClient()
    client.force_authenticate(user=test_user)
    return client


@pytest.fixture
def portfolio(test_user):
    """Create a test portfolio."""
    portfolio = Portfolio.objects.create(user=test_user)
    return portfolio


@pytest.fixture
def premium_user(db):
    """Create a premium user."""
    from apps.core.constants import UserTier
    user = User.objects.create_user(
        email='premium@example.com',
        username='premiumuser',
        password='TestPassword123!',
        tier=UserTier.PREMIUM
    )
    return user


@pytest.fixture
def admin_user(db):
    """Create an admin user."""
    user = User.objects.create_superuser(
        email='admin@example.com',
        username='admin',
        password='AdminPassword123!'
    )
    return user

