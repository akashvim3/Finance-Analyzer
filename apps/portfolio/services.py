"""
Portfolio Service - Business logic for portfolio operations.
"""
from decimal import Decimal
from django.db import transaction
from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.core.exceptions import PortfolioError, ValidationError


class PortfolioService:
    """
    Service layer for portfolio management operations.
    """

    @staticmethod
    def create_portfolio(user):
        """Create portfolio for new user."""
        portfolio, created = Portfolio.objects.get_or_create(user=user)
        return portfolio

    @staticmethod
    def get_portfolio(user):
        """Get user's portfolio."""
        try:
            return Portfolio.objects.get(user=user)
        except Portfolio.DoesNotExist:
            raise PortfolioError("Portfolio not found for user.")

    @staticmethod
    @transaction.atomic
    def add_asset(portfolio, symbol, asset_type, quantity, buy_price, buy_date, name=''):
        """
        Add asset to portfolio.
        """
        if quantity <= 0 or buy_price < 0:
            raise ValidationError("Quantity and price must be positive.")

        asset, created = Asset.objects.get_or_create(
            portfolio=portfolio,
            symbol=symbol,
            defaults={
                'asset_type': asset_type,
                'name': name or symbol,
                'quantity': quantity,
                'buy_price': buy_price,
                'buy_date': buy_date,
                'cost_basis': quantity * buy_price,
            }
        )

        if not created:
            # Asset exists, update quantity and average price
            total_quantity = asset.quantity + quantity
            total_cost = asset.cost_basis + (quantity * buy_price)
            asset.quantity = total_quantity
            asset.buy_price = total_cost / total_quantity if total_quantity > 0 else 0
            asset.cost_basis = total_cost
            asset.save()

        # Record transaction
        Transaction.objects.create(
            asset=asset,
            portfolio=portfolio,
            transaction_type='buy',
            quantity=quantity,
            price=buy_price,
            total_amount=quantity * buy_price,
            transaction_date=buy_date,
            notes=f"Added {quantity} shares"
        )

        return asset

    @staticmethod
    @transaction.atomic
    def sell_asset(asset, quantity, sell_price, sell_date):
        """
        Sell portion or all of an asset.
        """
        if quantity <= 0 or sell_price < 0:
            raise ValidationError("Quantity and price must be positive.")

        if quantity > asset.quantity:
            raise ValidationError(f"Cannot sell {quantity} - only {asset.quantity} available.")

        # Record transaction
        Transaction.objects.create(
            asset=asset,
            portfolio=asset.portfolio,
            transaction_type='sell',
            quantity=quantity,
            price=sell_price,
            total_amount=quantity * sell_price,
            transaction_date=sell_date,
            notes=f"Sold {quantity} shares @ ${sell_price}"
        )

        # Update asset quantity
        asset.quantity -= quantity

        if asset.quantity == 0:
            asset.delete()
        else:
            asset.save()

        return asset

    @staticmethod
    def delete_asset(asset):
        """Delete asset from portfolio."""
        asset.delete()

    @staticmethod
    def get_portfolio_summary(portfolio):
        """
        Get complete portfolio summary with all metrics.
        """
        assets = portfolio.assets.all()
        
        summary = {
            'portfolio_id': portfolio.id,
            'user_id': portfolio.user.id,
            'name': portfolio.name,
            'total_value': float(portfolio.total_value),
            'total_invested': float(portfolio.total_invested),
            'total_profit_loss': float(portfolio.total_profit_loss),
            'total_profit_loss_percent': float(portfolio.total_profit_loss_percent),
            'asset_count': assets.count(),
            'assets': [
                {
                    'id': a.id,
                    'symbol': a.symbol,
                    'name': a.name,
                    'quantity': float(a.quantity),
                    'current_price': float(a.current_price) if a.current_price else 0,
                    'current_value': float(a.current_value),
                    'cost_basis': float(a.cost_basis),
                    'profit_loss': float(a.profit_loss),
                    'profit_loss_percent': float(a.profit_loss_percent),
                    'allocation_percent': float(a.allocation_percent),
                }
                for a in assets
            ]
        }

        return summary

    @staticmethod
    def get_asset_allocation(portfolio):
        """
        Calculate asset allocation percentages.
        """
        assets = portfolio.assets.all()
        total_value = portfolio.total_value

        if total_value == 0:
            return {}

        allocation = {}
        for asset in assets:
            percentage = (asset.current_value / total_value) * 100
            allocation[asset.symbol] = float(percentage)

        return allocation

    @staticmethod
    def rebalance_suggestion(portfolio, target_allocation):
        """
        Suggest rebalancing based on target allocation.
        """
        current_allocation = PortfolioService.get_asset_allocation(portfolio)
        suggestions = []

        for symbol, target_percent in target_allocation.items():
            current_percent = current_allocation.get(symbol, 0)
            diff = target_percent - current_percent

            if abs(diff) > 1:  # Only suggest if >1% difference
                try:
                    asset = Asset.objects.get(portfolio=portfolio, symbol=symbol)
                    suggestions.append({
                        'symbol': symbol,
                        'current_percent': current_percent,
                        'target_percent': target_percent,
                        'difference': diff,
                        'action': 'buy' if diff > 0 else 'sell',
                        'amount_needed': (diff / 100) * portfolio.total_value,
                    })
                except Asset.DoesNotExist:
                    pass

        return suggestions

