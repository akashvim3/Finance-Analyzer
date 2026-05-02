"""
ViewSets for analytics app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.analytics.models import AnalyticsCache
from apps.analytics.serializers import (
    AnalyticsCacheSerializer, PortfolioMetricsSerializer,
    AssetPerformanceSerializer, AllocationSerializer, CorrelationMatrixSerializer
)
from apps.analytics.services import AnalyticsService
from apps.portfolio.models import Portfolio, Asset


class AnalyticsViewSet(viewsets.ViewSet):
    """
    ViewSet for portfolio analytics.
    Provides metrics, performance, risk analysis.
    """
    permission_classes = [IsAuthenticated]

    def get_portfolio(self):
        """Get current user's portfolio."""
        return Portfolio.objects.get(user=self.request.user)

    @action(detail=False, methods=['get'])
    def metrics(self, request):
        """Get portfolio metrics (CAGR, volatility, Sharpe, etc)."""
        try:
            portfolio = self.get_portfolio()
            
            metrics = {
                'total_value': portfolio.total_value,
                'total_invested': portfolio.total_invested,
                'total_profit_loss': portfolio.total_profit_loss,
                'total_profit_loss_percent': portfolio.total_profit_loss_percent,
                'ytd_return': portfolio.ytd_return,
                'cagr': AnalyticsService.calculate_cagr(portfolio),
                'volatility': portfolio.volatility,
                'sharpe_ratio': portfolio.sharpe_ratio,
                'max_drawdown': portfolio.max_drawdown,
            }
            
            serializer = PortfolioMetricsSerializer(metrics)
            return Response(serializer.data)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def performance(self, request):
        """Get detailed asset performance."""
        try:
            portfolio = self.get_portfolio()
            assets = portfolio.assets.all()
            
            performance_data = []
            for asset in assets:
                performance_data.append({
                    'symbol': asset.symbol,
                    'name': asset.name,
                    'quantity': asset.quantity,
                    'buy_price': asset.buy_price,
                    'current_price': asset.current_price,
                    'current_value': asset.current_value,
                    'profit_loss': asset.profit_loss,
                    'profit_loss_percent': asset.profit_loss_percent,
                    'allocation_percent': asset.allocation_percent,
                })
            
            serializer = AssetPerformanceSerializer(performance_data, many=True)
            return Response(serializer.data)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def risk(self, request):
        """Get risk metrics."""
        try:
            portfolio = self.get_portfolio()
            
            risk_metrics = {
                'volatility': portfolio.volatility,
                'sharpe_ratio': portfolio.sharpe_ratio,
                'max_drawdown': portfolio.max_drawdown,
                'risk_level': 'High' if portfolio.volatility and portfolio.volatility > 0.25 
                            else 'Moderate' if portfolio.volatility and portfolio.volatility > 0.15 
                            else 'Low',
            }
            
            return Response(risk_metrics)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def allocation(self, request):
        """Get asset allocation."""
        try:
            portfolio = self.get_portfolio()
            allocation = AnalyticsService.calculate_asset_allocation(portfolio)
            
            data = [
                {'symbol': symbol, 'allocation_percent': percent}
                for symbol, percent in sorted(allocation.items(), key=lambda x: x[1], reverse=True)
            ]
            
            serializer = AllocationSerializer(data, many=True)
            return Response(serializer.data)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def correlation(self, request):
        """Get asset correlation matrix."""
        try:
            portfolio = self.get_portfolio()
            correlation_matrix = AnalyticsService.calculate_correlation_matrix(portfolio)
            
            return Response({'matrix': correlation_matrix})
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get complete analytics summary."""
        try:
            portfolio = self.get_portfolio()
            
            summary = {
                'metrics': {
                    'total_value': float(portfolio.total_value),
                    'total_invested': float(portfolio.total_invested),
                    'total_profit_loss': float(portfolio.total_profit_loss),
                    'total_profit_loss_percent': float(portfolio.total_profit_loss_percent),
                },
                'performance': {
                    'ytd_return': float(portfolio.ytd_return) if portfolio.ytd_return else None,
                    'cagr': float(AnalyticsService.calculate_cagr(portfolio)),
                },
                'risk': {
                    'volatility': float(portfolio.volatility) if portfolio.volatility else None,
                    'sharpe_ratio': float(portfolio.sharpe_ratio) if portfolio.sharpe_ratio else None,
                    'max_drawdown': float(portfolio.max_drawdown) if portfolio.max_drawdown else None,
                },
                'allocation': AnalyticsService.calculate_asset_allocation(portfolio),
            }
            
            return Response(summary)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

