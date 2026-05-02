"""
Views for rendering frontend templates.
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from apps.portfolio.models import Portfolio, Asset
from apps.notifications.models import Notification
from apps.analytics.services import AnalyticsService


def index(request):
    """Landing page."""
    return render(request, 'index.html')


def login_view(request):
    """Login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'login.html')


def register_view(request):
    """Registration page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'register.html')


@login_required(login_url='login')
def dashboard(request):
    """Dashboard with portfolio overview."""
    user = request.user
    try:
        portfolio = Portfolio.objects.get(user=user, is_active=True)
        assets = portfolio.assets.all()[:5]  # Top 5 holdings
        
        context = {
            'portfolio': portfolio,
            'assets': assets,
            'total_assets': portfolio.assets.count(),
        }
    except Portfolio.DoesNotExist:
        context = {
            'portfolio': None,
            'assets': [],
            'total_assets': 0,
        }
    
    return render(request, 'dashboard.html', context)


@login_required(login_url='login')
def portfolio(request):
    """Portfolio management page."""
    user = request.user
    try:
        portfolio = Portfolio.objects.get(user=user, is_active=True)
        assets = portfolio.assets.all()
        
        context = {
            'portfolio': portfolio,
            'assets': assets,
        }
    except Portfolio.DoesNotExist:
        context = {
            'portfolio': None,
            'assets': [],
        }
    
    return render(request, 'portfolio.html', context)


@login_required(login_url='login')
def analytics(request):
    """Analytics page."""
    user = request.user
    try:
        portfolio = Portfolio.objects.get(user=user, is_active=True)
        analytics_service = AnalyticsService(portfolio)
        
        metrics = {
            'total_value': analytics_service.get_total_value(),
            'total_cost': analytics_service.get_total_cost(),
            'gain_loss': analytics_service.get_gain_loss(),
            'cagr': analytics_service.calculate_cagr(),
            'volatility': analytics_service.calculate_volatility(),
            'sharpe_ratio': analytics_service.calculate_sharpe_ratio(),
        }
        
        context = {
            'portfolio': portfolio,
            'metrics': metrics,
        }
    except Portfolio.DoesNotExist:
        context = {
            'portfolio': None,
            'metrics': {},
        }
    
    return render(request, 'analytics.html', context)


@login_required(login_url='login')
def news(request):
    """News page."""
    context = {}
    return render(request, 'news.html', context)


@login_required(login_url='login')
def reports(request):
    """Reports page."""
    context = {}
    return render(request, 'reports.html', context)


@login_required(login_url='login')
def notifications(request):
    """Notifications page."""
    user = request.user
    user_notifications = Notification.objects.filter(
        user=user
    ).order_by('-created_at')[:50]
    
    context = {
        'notifications': user_notifications,
    }
    return render(request, 'notifications.html', context)


@login_required(login_url='login')
def profile(request):
    """User profile settings page."""
    context = {
        'user': request.user,
    }
    return render(request, 'profile.html', context)


@login_required(login_url='login')
def chatbot(request):
    """AI chatbot page."""
    context = {}
    return render(request, 'chatbot.html', context)


def error_404(request, exception=None):
    """404 error page."""
    return render(request, '404.html', status=404)


def error_500(request):
    """500 error page."""
    return render(request, '500.html', status=500)


@login_required(login_url='login')
@require_http_methods(["POST"])
def logout_view(request):
    """Logout endpoint."""
    from django.contrib.auth import logout
    logout(request)
    return redirect('/')

