"""
Tests for portfolio app.
"""
import pytest
from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.portfolio.services import PortfolioService
from apps.core.constants import AssetType, TransactionType


@pytest.mark.django_db
class TestPortfolioService:
    """Test portfolio service functions."""

    def test_create_portfolio(self, test_user):
        """Test portfolio creation."""
        portfolio = PortfolioService.create_portfolio(test_user)
        assert portfolio.user == test_user
        assert portfolio.total_value == Decimal('0.00')

    def test_add_asset(self, portfolio):
        """Test adding asset to portfolio."""
        asset_data = {
            'symbol': 'AAPL',
            'name': 'Apple Inc',
            'asset_type': AssetType.STOCK,
            'quantity': Decimal('10.00'),
            'current_price': Decimal('150.00')
        }
        asset = Asset.objects.create(
            portfolio=portfolio,
            **asset_data
        )
        assert asset.symbol == 'AAPL'
        assert asset.quantity == Decimal('10.00')


class PortfolioAPITest(APITestCase):
    """Test portfolio API endpoints."""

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

    def test_get_portfolio(self):
        """Test get portfolio."""
        response = self.client.get('/api/portfolio/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_asset(self):
        """Test create asset."""
        data = {
            'symbol': 'AAPL',
            'name': 'Apple Inc',
            'asset_type': AssetType.STOCK,
            'quantity': '10.00',
            'current_price': '150.00'
        }
        response = self.client.post(
            f'/api/portfolio/{self.portfolio.id}/assets/',
            data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class TransactionTest(TestCase):
    """Test transaction model and logic."""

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
        self.asset = Asset.objects.create(
            portfolio=self.portfolio,
            symbol='AAPL',
            name='Apple Inc',
            asset_type=AssetType.STOCK,
            quantity=Decimal('10.00'),
            current_price=Decimal('150.00')
        )

    def test_create_buy_transaction(self):
        """Test creating a buy transaction."""
        transaction = Transaction.objects.create(
            asset=self.asset,
            transaction_type=TransactionType.BUY,
            quantity=Decimal('5.00'),
            price_at_transaction=Decimal('150.00'),
            total_value=Decimal('750.00')
        )
        self.assertEqual(transaction.quantity, Decimal('5.00'))
        self.assertEqual(transaction.transaction_type, TransactionType.BUY)

