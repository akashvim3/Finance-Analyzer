"""
ViewSets for portfolio app.
"""
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.portfolio.models import Portfolio, Asset, Transaction
from apps.portfolio.serializers import (
    PortfolioSerializer, PortfolioDetailSerializer, PortfolioUpdateSerializer,
    AssetSerializer, AssetDetailSerializer, AssetCreateSerializer, AssetSellSerializer,
    PortfolioAllocationSerializer, PortfolioSummarySerializer, TransactionSerializer
)
from apps.portfolio.services import PortfolioService
from apps.analytics.services import AnalyticsService
from apps.core.exceptions import PortfolioError


class PortfolioViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for user portfolio.
    GET: List portfolios, retrieve portfolio
    """
    permission_classes = [IsAuthenticated]
    serializer_class = PortfolioDetailSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['created_at', 'total_value']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return only the authenticated user's portfolio."""
        return Portfolio.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        """Use detail serializer for retrieve, list serializer for list."""
        if self.action == 'retrieve':
            return PortfolioDetailSerializer
        return PortfolioSerializer

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """Get portfolio summary with all metrics."""
        portfolio = self.get_object()
        summary = PortfolioService.get_portfolio_summary(portfolio)
        serializer = PortfolioSummarySerializer(summary)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def allocation(self, request, pk=None):
        """Get asset allocation percentages."""
        portfolio = self.get_object()
        allocation = PortfolioService.get_asset_allocation(portfolio)
        
        data = [
            {'symbol': symbol, 'allocation_percent': percent}
            for symbol, percent in allocation.items()
        ]
        serializer = PortfolioAllocationSerializer(data, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def recalculate_metrics(self, request, pk=None):
        """Manually recalculate portfolio metrics."""
        portfolio = self.get_object()
        AnalyticsService.recalculate_portfolio_metrics(portfolio)
        
        return Response({
            'status': 'success',
            'message': 'Portfolio metrics recalculated successfully'
        })


class AssetViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet
):
    """
    ViewSet for managing portfolio assets.
    CRUD operations for assets.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = AssetSerializer
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ['symbol', 'name']
    filterset_fields = ['asset_type']
    ordering_fields = ['symbol', 'current_value', 'profit_loss_percent']
    ordering = ['-current_value']

    def get_queryset(self):
        """Return only assets from user's portfolio."""
        portfolio = Portfolio.objects.get(user=self.request.user)
        return Asset.objects.filter(portfolio=portfolio)

    def get_serializer_class(self):
        """Use specific serializer based on action."""
        if self.action == 'create':
            return AssetCreateSerializer
        elif self.action == 'sell':
            return AssetSellSerializer
        elif self.action == 'retrieve':
            return AssetDetailSerializer
        return AssetSerializer

    def create(self, request, *args, **kwargs):
        """Create new asset in portfolio."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            portfolio = PortfolioService.get_portfolio(request.user)
            asset = PortfolioService.add_asset(
                portfolio=portfolio,
                symbol=serializer.validated_data['symbol'],
                asset_type=serializer.validated_data['asset_type'],
                quantity=serializer.validated_data['quantity'],
                buy_price=serializer.validated_data['buy_price'],
                buy_date=serializer.validated_data['buy_date'],
                name=serializer.validated_data.get('name', '')
            )
            
            # Recalculate portfolio metrics
            AnalyticsService.recalculate_portfolio_metrics(portfolio)
            
            output_serializer = AssetSerializer(asset)
            return Response(output_serializer.data, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            raise PortfolioError(str(e))

    @action(detail=True, methods=['post'])
    def sell(self, request, pk=None):
        """Sell an asset."""
        asset = self.get_object()
        serializer = AssetSellSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            PortfolioService.sell_asset(
                asset=asset,
                quantity=serializer.validated_data['quantity'],
                sell_price=serializer.validated_data['sell_price'],
                sell_date=serializer.validated_data['sell_date']
            )
            
            # Recalculate portfolio metrics
            portfolio = asset.portfolio
            AnalyticsService.recalculate_portfolio_metrics(portfolio)
            
            return Response({
                'status': 'success',
                'message': f'Successfully sold {serializer.validated_data["quantity"]} shares'
            })
        
        except Exception as e:
            raise PortfolioError(str(e))

    def destroy(self, request, *args, **kwargs):
        """Delete asset from portfolio."""
        asset = self.get_object()
        portfolio = asset.portfolio
        
        super().destroy(request, *args, **kwargs)
        
        # Recalculate portfolio metrics after deletion
        AnalyticsService.recalculate_portfolio_metrics(portfolio)
        
        return Response(status=status.HTTP_204_NO_CONTENT)


class TransactionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    """
    ViewSet for viewing transaction history.
    Read-only operations.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = TransactionSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['asset__symbol', 'transaction_type', 'transaction_date']
    ordering_fields = ['transaction_date', 'total_amount']
    ordering = ['-transaction_date']

    def get_queryset(self):
        """Return only transactions from user's portfolio."""
        portfolio = Portfolio.objects.get(user=self.request.user)
        return Transaction.objects.filter(portfolio=portfolio)

