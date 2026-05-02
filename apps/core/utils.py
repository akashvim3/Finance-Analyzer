"""
Utility functions for Portfolio Analyzer SaaS.
"""
from decimal import Decimal
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class DateUtils:
    """Date utility functions."""
    
    @staticmethod
    def get_date_range(days=30):
        """Get date range for last N days."""
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        return start_date, end_date

    @staticmethod
    def get_year_start():
        """Get start of current year."""
        today = datetime.now().date()
        return datetime(today.year, 1, 1).date()

    @staticmethod
    def get_month_start():
        """Get start of current month."""
        today = datetime.now().date()
        return datetime(today.year, today.month, 1).date()


class DecimalUtils:
    """Decimal utility functions for financial calculations."""
    
    @staticmethod
    def to_decimal(value):
        """Convert value to Decimal safely."""
        try:
            return Decimal(str(value))
        except:
            return Decimal('0')

    @staticmethod
    def calculate_percentage(value, total):
        """Calculate percentage."""
        if total == 0:
            return Decimal('0')
        return (Decimal(str(value)) / Decimal(str(total))) * Decimal('100')

    @staticmethod
    def round_decimal(value, places=2):
        """Round Decimal to specified places."""
        if isinstance(value, Decimal):
            return value.quantize(Decimal(10) ** -places)
        return Decimal(str(value)).quantize(Decimal(10) ** -places)


class FinancialUtils:
    """Financial calculation utilities."""
    
    @staticmethod
    def calculate_cagr(start_value, end_value, years):
        """
        Calculate Compound Annual Growth Rate.
        CAGR = (End Value / Start Value)^(1/Years) - 1
        """
        if start_value <= 0 or years == 0:
            return Decimal('0')
        
        start = Decimal(str(start_value))
        end = Decimal(str(end_value))
        years_dec = Decimal(str(years))
        
        ratio = end / start
        cagr = ratio.ln() / years_dec.ln() - 1
        return cagr * 100

    @staticmethod
    def calculate_roi(initial_investment, current_value):
        """
        Calculate Return on Investment.
        ROI = (Current Value - Initial Investment) / Initial Investment * 100
        """
        if initial_investment == 0:
            return Decimal('0')
        
        initial = Decimal(str(initial_investment))
        current = Decimal(str(current_value))
        
        roi = ((current - initial) / initial) * 100
        return DecimalUtils.round_decimal(roi)

    @staticmethod
    def calculate_volatility(prices):
        """
        Calculate price volatility (standard deviation of returns).
        """
        import statistics
        if len(prices) < 2:
            return Decimal('0')
        
        returns = []
        for i in range(1, len(prices)):
            previous = Decimal(str(prices[i - 1]))
            current = Decimal(str(prices[i]))
            daily_return = ((current - previous) / previous) * 100
            returns.append(float(daily_return))
        
        volatility = statistics.stdev(returns) if len(returns) > 1 else 0
        return DecimalUtils.to_decimal(volatility)

    @staticmethod
    def calculate_sharpe_ratio(returns, risk_free_rate=2.0):
        """
        Calculate Sharpe Ratio.
        Sharpe Ratio = (Portfolio Return - Risk Free Rate) / Volatility
        """
        import statistics
        if len(returns) == 0:
            return Decimal('0')
        
        avg_return = statistics.mean(returns)
        volatility = statistics.stdev(returns) if len(returns) > 1 else 0
        
        if volatility == 0:
            return Decimal('0')
        
        sharpe = (avg_return - risk_free_rate) / volatility
        return DecimalUtils.to_decimal(sharpe)


class ValidationUtils:
    """Validation utility functions."""
    
    @staticmethod
    def validate_email(email):
        """Validate email format."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_positive_decimal(value):
        """Validate value is positive Decimal."""
        try:
            decimal_value = Decimal(str(value))
            return decimal_value > 0
        except:
            return False

    @staticmethod
    def validate_percentage(value):
        """Validate value is valid percentage (0-100)."""
        try:
            decimal_value = Decimal(str(value))
            return Decimal('0') <= decimal_value <= Decimal('100')
        except:
            return False

