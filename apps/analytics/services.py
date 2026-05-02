"""
Analytics Service - Portfolio metrics and performance calculations.
"""
from decimal import Decimal
from datetime import datetime, timedelta
import numpy as np
from django.db.models import Sum, Q
from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.analytics.models import AnalyticsCache
from apps.pricing.models import PriceHistory
from apps.core.constants import RISK_FREE_RATE, TRADING_DAYS_PER_YEAR


class AnalyticsService:
    """
    Service for calculating portfolio analytics and metrics.
    """

    @staticmethod
    def calculate_total_value(portfolio):
        """Calculate total portfolio value."""
        total = portfolio.assets.aggregate(
            total=Sum('current_value')
        )['total'] or Decimal('0')
        return total

    @staticmethod
    def calculate_total_invested(portfolio):
        """Calculate total amount invested."""
        total = portfolio.assets.aggregate(
            total=Sum('cost_basis')
        )['total'] or Decimal('0')
        return total

    @staticmethod
    def calculate_profit_loss(portfolio):
        """Calculate total profit/loss."""
        total_value = AnalyticsService.calculate_total_value(portfolio)
        total_invested = AnalyticsService.calculate_total_invested(portfolio)
        return total_value - total_invested

    @staticmethod
    def calculate_cagr(portfolio, years=1):
        """
        Calculate Compound Annual Growth Rate.
        CAGR = (End Value / Start Value)^(1/n) - 1
        """
        start_date = datetime.now() - timedelta(days=365*years)
        
        transactions = Transaction.objects.filter(
            portfolio=portfolio,
            transaction_date__lte=start_date,
            transaction_type='buy'
        ).aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')

        end_value = AnalyticsService.calculate_total_value(portfolio)

        if transactions == 0 or end_value == 0:
            return 0

        cagr = ((end_value / transactions) ** (1/years) - 1) * 100
        return float(cagr)

    @staticmethod
    def calculate_volatility(portfolio, days=365):
        """
        Calculate portfolio volatility (standard deviation of returns).
        """
        assets = portfolio.assets.all()
        
        if not assets.exists():
            return 0

        returns_list = []

        for asset in assets:
            price_history = PriceHistory.objects.filter(
                symbol=asset.symbol,
                date__gte=datetime.now().date() - timedelta(days=days)
            ).order_by('date').values_list('price', flat=True)

            if len(price_history) > 1:
                prices = np.array([float(p) for p in price_history])
                daily_returns = np.diff(prices) / prices[:-1]
                returns_list.extend(daily_returns)

        if not returns_list:
            return 0

        volatility = np.std(returns_list) * np.sqrt(TRADING_DAYS_PER_YEAR)
        return float(volatility)

    @staticmethod
    def calculate_sharpe_ratio(portfolio, days=365):
        """
        Calculate Sharpe Ratio.
        Sharpe = (Return - Risk-Free Rate) / Volatility
        """
        total_return = AnalyticsService.calculate_total_return_percent(portfolio, days)
        volatility = AnalyticsService.calculate_volatility(portfolio, days)

        if volatility == 0:
            return 0

        sharpe = (total_return - RISK_FREE_RATE) / volatility
        return float(sharpe)

    @staticmethod
    def calculate_max_drawdown(portfolio):
        """
        Calculate maximum drawdown (largest peak-to-trough decline).
        """
        values = []
        
        # Get portfolio value history from transactions
        transactions = Transaction.objects.filter(
            portfolio=portfolio
        ).order_by('transaction_date')

        current_value = 0
        for txn in transactions:
            if txn.transaction_type == 'buy':
                current_value += txn.total_amount
            else:
                current_value -= txn.total_amount
            values.append(float(current_value))

        if not values:
            return 0

        running_max = np.maximum.accumulate(values)
        drawdown = (np.array(values) - running_max) / running_max
        max_drawdown = np.min(drawdown) * 100

        return float(max_drawdown)

    @staticmethod
    def calculate_total_return_percent(portfolio, days=365):
        """Calculate total return percentage."""
        total_value = AnalyticsService.calculate_total_value(portfolio)
        total_invested = AnalyticsService.calculate_total_invested(portfolio)

        if total_invested == 0:
            return 0

        return ((total_value - total_invested) / total_invested) * 100

    @staticmethod
    def calculate_asset_allocation(portfolio):
        """
        Calculate percentage allocation per asset.
        """
        total_value = AnalyticsService.calculate_total_value(portfolio)
        
        if total_value == 0:
            return {}

        allocation = {}
        for asset in portfolio.assets.all():
            percentage = (asset.current_value / total_value) * 100
            allocation[asset.symbol] = float(percentage)

        return allocation

    @staticmethod
    def calculate_correlation_matrix(portfolio):
        """
        Calculate correlation matrix between assets.
        """
        assets = list(portfolio.assets.all())
        
        if len(assets) < 2:
            return {}

        returns_data = {}

        # Get returns for each asset
        for asset in assets:
            prices = PriceHistory.objects.filter(
                symbol=asset.symbol,
                date__gte=datetime.now().date() - timedelta(days=365)
            ).order_by('date').values_list('price', flat=True)

            if len(prices) > 1:
                prices_array = np.array([float(p) for p in prices])
                daily_returns = np.diff(prices_array) / prices_array[:-1]
                returns_data[asset.symbol] = daily_returns

        if len(returns_data) < 2:
            return {}

        # Calculate correlation
        symbols = list(returns_data.keys())
        correlation_matrix = {}

        for i, sym1 in enumerate(symbols):
            correlation_matrix[sym1] = {}
            for j, sym2 in enumerate(symbols):
                if len(returns_data[sym1]) > 0 and len(returns_data[sym2]) > 0:
                    corr = np.corrcoef(returns_data[sym1], returns_data[sym2])[0, 1]
                    correlation_matrix[sym1][sym2] = float(corr) if not np.isnan(corr) else 0

        return correlation_matrix

    @staticmethod
    def recalculate_portfolio_metrics(portfolio):
        """
        Recalculate all metrics and update cache.
        Called by Celery task or signal handler.
        """
        # Update asset values from latest prices
        for asset in portfolio.assets.all():
            latest_price = PriceHistory.objects.filter(
                symbol=asset.symbol
            ).order_by('-date').first()

            if latest_price:
                asset.current_price = latest_price.price
                asset.current_value = asset.quantity * latest_price.price
                asset.profit_loss = asset.current_value - asset.cost_basis
                if asset.cost_basis != 0:
                    asset.profit_loss_percent = (asset.profit_loss / asset.cost_basis) * 100
                asset.save()

        # Calculate portfolio totals
        total_value = AnalyticsService.calculate_total_value(portfolio)
        total_invested = AnalyticsService.calculate_total_invested(portfolio)
        profit_loss = AnalyticsService.calculate_profit_loss(portfolio)

        portfolio.total_value = total_value
        portfolio.total_invested = total_invested
        portfolio.total_profit_loss = profit_loss

        if total_invested != 0:
            portfolio.total_profit_loss_percent = (profit_loss / total_invested) * 100

        # Calculate allocation percentages
        for asset in portfolio.assets.all():
            if total_value != 0:
                asset.allocation_percent = (asset.current_value / total_value) * 100
                asset.save()

        # Calculate complex metrics
        portfolio.volatility = AnalyticsService.calculate_volatility(portfolio)
        portfolio.sharpe_ratio = AnalyticsService.calculate_sharpe_ratio(portfolio)
        portfolio.max_drawdown = AnalyticsService.calculate_max_drawdown(portfolio)
        portfolio.ytd_return = AnalyticsService.calculate_total_return_percent(portfolio, 1)
        portfolio.one_year_return = AnalyticsService.calculate_total_return_percent(portfolio, 1)
        portfolio.last_calculated_at = datetime.now()

        portfolio.save()

        # Update cache
        cache, _ = AnalyticsCache.objects.get_or_create(portfolio=portfolio)
        cache.total_return = portfolio.total_profit_loss_percent
        cache.total_return_amount = portfolio.total_profit_loss
        cache.volatility = portfolio.volatility
        cache.sharpe_ratio = portfolio.sharpe_ratio
        cache.max_drawdown = portfolio.max_drawdown
        cache.cagr = AnalyticsService.calculate_cagr(portfolio)
        cache.allocation_json = AnalyticsService.calculate_asset_allocation(portfolio)
        cache.correlation_matrix = AnalyticsService.calculate_correlation_matrix(portfolio)
        cache.save()

        return portfolio

