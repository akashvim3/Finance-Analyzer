"""
Tests for analytics app.
"""
import pytest
from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.analytics.services import AnalyticsService
from apps.core.constants import AssetType, TransactionType


@pytest.mark.django_db
class TestAnalyticsService:
    """Test analytics service calculations."""

    def test_calculate_portfolio_value(self, portfolio):
        """Test portfolio value calculation."""
        # Create assets
        Asset.objects.create(
            portfolio=portfolio,
            symbol='AAPL',
            name='Apple',
            asset_type=AssetType.STOCK,
            quantity=Decimal('10'),
            current_price=Decimal('150.00')
        )
        Asset.objects.create(
            portfolio=portfolio,
            symbol='GOOGL',
            name='Google',
            asset_type=AssetType.STOCK,
            quantity=Decimal('5'),
            current_price=Decimal('2800.00')
        )
        
        total_value = AnalyticsService.calculate_portfolio_value(portfolio)
        expected = (Decimal('10') * Decimal('150.00')) + (Decimal('5') * Decimal('2800.00'))
        assert total_value == expected

    def test_calculate_asset_allocation(self, portfolio):
        """Test asset allocation calculation."""
        Asset.objects.create(
            portfolio=portfolio,
            symbol='AAPL',
            name='Apple',
            asset_type=AssetType.STOCK,
            quantity=Decimal('10'),
            current_price=Decimal('150.00')
        )
        
        allocation = AnalyticsService.calculate_asset_allocation(portfolio)
        assert isinstance(allocation, dict)
        assert 'AAPL' in allocation


class AnalyticsAPITest(APITestCase):
    """Test analytics API endpoints."""

    def setUp(self):
        """Setup test data."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='TestPassword123!'
        )
        self.portfolio = Portfolio.objects.create(user=self.user)
        self.client.force_authenticate(user=self.user)

    def test_get_analytics(self):
        """Test get analytics endpoint."""
        response = self.client.get('/api/analytics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_portfolio_performance(self):
        """Test portfolio performance endpoint."""
        response = self.client.get(
            '/api/analytics/performance/',
            {'portfolio_id': self.portfolio.id}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

