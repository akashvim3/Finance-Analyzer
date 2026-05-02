"""
Serializers for analytics app.
"""
from rest_framework import serializers
from apps.analytics.models import AnalyticsCache
from apps.portfolio.models import Portfolio


class AnalyticsCacheSerializer(serializers.ModelSerializer):
    """Serializer for analytics cache."""
    
    class Meta:
        model = AnalyticsCache
        fields = (
            'id', 'portfolio', 'total_return', 'total_return_amount',
            'ytd_return', 'three_month_return', 'one_year_return', 'cagr',
            'volatility', 'sharpe_ratio', 'max_drawdown', 'best_day', 'worst_day',
            'correlation_matrix', 'created_at', 'updated_at'
        )
        read_only_fields = fields


class PortfolioMetricsSerializer(serializers.Serializer):
    """Serializer for portfolio metrics."""
    total_value = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_invested = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss_percent = serializers.FloatField()
    
    # Performance
    ytd_return = serializers.FloatField(allow_null=True)
    cagr = serializers.FloatField(allow_null=True)
    
    # Risk
    volatility = serializers.FloatField(allow_null=True)
    sharpe_ratio = serializers.FloatField(allow_null=True)
    max_drawdown = serializers.FloatField(allow_null=True)


class AssetPerformanceSerializer(serializers.Serializer):
    """Serializer for individual asset performance."""
    symbol = serializers.CharField()
    name = serializers.CharField()
    quantity = serializers.DecimalField(max_digits=18, decimal_places=8)
    buy_price = serializers.DecimalField(max_digits=18, decimal_places=8)
    current_price = serializers.DecimalField(max_digits=18, decimal_places=8, allow_null=True)
    current_value = serializers.DecimalField(max_digits=20, decimal_places=2)
    profit_loss = serializers.DecimalField(max_digits=20, decimal_places=2)
    profit_loss_percent = serializers.FloatField()
    allocation_percent = serializers.FloatField()


class PerformanceComparisonSerializer(serializers.Serializer):
    """Serializer for performance comparison."""
    symbol = serializers.CharField()
    total_return = serializers.FloatField()
    ytd_return = serializers.FloatField()
    ranking = serializers.IntegerField()


class AllocationSerializer(serializers.Serializer):
    """Serializer for asset allocation."""
    symbol = serializers.CharField()
    allocation_percent = serializers.FloatField()


class CorrelationMatrixSerializer(serializers.Serializer):
    """Serializer for correlation matrix."""
    matrix = serializers.DictField()

