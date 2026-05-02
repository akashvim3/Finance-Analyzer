"""
Serializers for portfolio app.
"""
from rest_framework import serializers
from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.core.constants import AssetType, TransactionType


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model."""
    
    class Meta:
        model = Transaction
        fields = (
            'id', 'asset', 'transaction_type', 'quantity', 'price',
            'total_amount', 'transaction_date', 'fees', 'notes', 'created_at'
        )
        read_only_fields = ('id', 'total_amount', 'created_at')


class AssetSerializer(serializers.ModelSerializer):
    """Serializer for Asset model."""
    asset_type_display = serializers.CharField(source='get_asset_type_display', read_only=True)
    
    class Meta:
        model = Asset
        fields = (
            'id', 'portfolio', 'symbol', 'asset_type', 'asset_type_display',
            'name', 'quantity', 'buy_price', 'buy_date', 'current_price',
            'current_value', 'cost_basis', 'profit_loss', 'profit_loss_percent',
            'allocation_percent', 'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'current_value', 'cost_basis', 'profit_loss',
            'profit_loss_percent', 'allocation_percent', 'created_at', 'updated_at'
        )

    def validate_quantity(self, value):
        """Validate quantity is positive."""
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value

    def validate_buy_price(self, value):
        """Validate buy price is non-negative."""
        if value < 0:
            raise serializers.ValidationError("Buy price cannot be negative.")
        return value


class AssetDetailSerializer(AssetSerializer):
    """Detailed asset serializer with transaction history."""
    transactions = TransactionSerializer(many=True, read_only=True)
    
    class Meta(AssetSerializer.Meta):
        fields = AssetSerializer.Meta.fields + ('transactions',)


class PortfolioSerializer(serializers.ModelSerializer):
    """Serializer for Portfolio model."""
    user_email = serializers.CharField(source='user.email', read_only=True)
    asset_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Portfolio
        fields = (
            'id', 'user', 'user_email', 'name', 'description',
            'total_value', 'total_invested', 'total_profit_loss',
            'total_profit_loss_percent', 'ytd_return', 'three_month_return',
            'one_year_return', 'volatility', 'sharpe_ratio', 'max_drawdown',
            'is_public', 'asset_count', 'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'user', 'total_value', 'total_invested', 'total_profit_loss',
            'total_profit_loss_percent', 'ytd_return', 'three_month_return',
            'one_year_return', 'volatility', 'sharpe_ratio', 'max_drawdown',
            'created_at', 'updated_at'
        )

    def get_asset_count(self, obj):
        """Get number of assets in portfolio."""
        return obj.assets.count()


class PortfolioDetailSerializer(PortfolioSerializer):
    """Detailed portfolio serializer with assets."""
    assets = AssetSerializer(many=True, read_only=True)
    
    class Meta(PortfolioSerializer.Meta):
        fields = PortfolioSerializer.Meta.fields + ('assets',)


class PortfolioUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating portfolio."""
    
    class Meta:
        model = Portfolio
        fields = ('name', 'description', 'is_public')


class AssetCreateSerializer(serializers.Serializer):
    """Serializer for creating assets."""
    symbol = serializers.CharField(max_length=50)
    asset_type = serializers.ChoiceField(choices=AssetType.choices)
    name = serializers.CharField(max_length=255, required=False)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=8)
    buy_price = serializers.DecimalField(max_digits=18, decimal_places=8)
    buy_date = serializers.DateField()

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value

    def validate_buy_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Buy price cannot be negative.")
        return value


class AssetSellSerializer(serializers.Serializer):
    """Serializer for selling assets."""
    quantity = serializers.DecimalField(max_digits=18, decimal_places=8)
    sell_price = serializers.DecimalField(max_digits=18, decimal_places=8)
    sell_date = serializers.DateField()

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value

    def validate_sell_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Sell price cannot be negative.")
        return value


class PortfolioAllocationSerializer(serializers.Serializer):
    """Serializer for portfolio allocation."""
    symbol = serializers.CharField()
    allocation_percent = serializers.FloatField()
    current_value = serializers.DecimalField(max_digits=20, decimal_places=2)


class PortfolioSummarySerializer(serializers.Serializer):
    """Serializer for portfolio summary."""
    total_value = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_invested = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss_percent = serializers.FloatField()
    asset_count = serializers.IntegerField()
    assets = AssetSerializer(many=True)

