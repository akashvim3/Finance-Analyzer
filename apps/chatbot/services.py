"""
Chatbot Service - AI assistant for portfolio analysis and market insights.
"""
from apps.chatbot.models import ChatSession, ChatLog
from apps.portfolio.services import PortfolioService
from apps.analytics.services import AnalyticsService


class ChatbotService:
    """
    Service for AI chatbot interactions.
    Uses rule-based system with optional OpenAI integration.
    """

    @staticmethod
    def create_session(user, title=''):
        """Create new chat session."""
        session = ChatSession.objects.create(
            user=user,
            title=title or f"Chat Session - {user.email}"
        )
        return session

    @staticmethod
    def get_session(session_id, user):
        """Get chat session (verify ownership)."""
        try:
            return ChatSession.objects.get(id=session_id, user=user)
        except ChatSession.DoesNotExist:
            return None

    @staticmethod
    def add_message(session, content, message_type='user'):
        """Add message to chat session."""
        message = ChatLog.objects.create(
            session=session,
            user=session.user,
            content=content,
            message_type=message_type,
            structured_data={}
        )
        return message

    @staticmethod
    def get_session_history(session):
        """Get all messages in a session."""
        return ChatLog.objects.filter(session=session).order_by('created_at')

    @staticmethod
    def process_user_message(session, user_message):
        """
        Process user message and generate AI response.
        Uses rule-based system to detect intent.
        """
        # Add user message
        ChatbotService.add_message(session, user_message, 'user')

        # Detect intent and generate response
        response, structured_data = ChatbotService.generate_response(
            session.user,
            user_message
        )

        # Add AI response
        ai_message = ChatbotService.add_message(
            session,
            response,
            'ai'
        )
        ai_message.structured_data = structured_data
        ai_message.save()

        return response, structured_data

    @staticmethod
    def generate_response(user, message):
        """
        Generate AI response based on user message.
        Rule-based system with intent detection.
        """
        message_lower = message.lower()
        portfolio = PortfolioService.get_portfolio(user)

        # Intent Detection
        if any(word in message_lower for word in ['portfolio', 'summary', 'overview', 'what do i']):
            return ChatbotService.analyze_portfolio(portfolio)

        elif any(word in message_lower for word in ['risk', 'volatile', 'sharpe', 'drawdown']):
            return ChatbotService.analyze_risk(portfolio)

        elif any(word in message_lower for word in ['allocation', 'diversif', 'spread']):
            return ChatbotService.analyze_allocation(portfolio)

        elif any(word in message_lower for word in ['rebalance', 'suggest']):
            return ChatbotService.suggest_rebalancing(portfolio)

        elif any(word in message_lower for word in ['profit', 'loss', 'return', 'gain']):
            return ChatbotService.analyze_performance(portfolio)

        elif any(word in message_lower for word in ['help', 'how do', 'what can']):
            return ChatbotService.show_help()

        else:
            return ChatbotService.general_response(message)

    @staticmethod
    def analyze_portfolio(portfolio):
        """Analyze and summarize portfolio."""
        summary = PortfolioService.get_portfolio_summary(portfolio)
        asset_count = summary['asset_count']
        total_value = summary['total_value']
        profit_loss = summary['total_profit_loss']
        profit_loss_pct = summary['total_profit_loss_percent']

        response = f"""
Your portfolio summary:
• Total Value: ${total_value:,.2f}
• Total Invested: ${summary['total_invested']:,.2f}
• Profit/Loss: ${profit_loss:,.2f} ({profit_loss_pct:+.2f}%)
• Assets: {asset_count}

{', '.join([f"{a['symbol']} ({a['allocation_percent']:.1f}%)" for a in summary['assets'][:5]])}
"""

        structured_data = {
            'type': 'portfolio_summary',
            'data': summary
        }

        return response.strip(), structured_data

    @staticmethod
    def analyze_risk(portfolio):
        """Analyze portfolio risk metrics."""
        cache = portfolio.analytics_cache

        response = f"""
Your portfolio risk profile:
• Volatility: {cache.volatility:.4f} (annualized)
• Sharpe Ratio: {cache.sharpe_ratio:.4f}
• Max Drawdown: {cache.max_drawdown:.2f}%

Risk Assessment: {'High' if cache.volatility > 0.25 else 'Moderate' if cache.volatility > 0.15 else 'Low'}

Recommendation: {'Consider diversifying' if cache.volatility > 0.25 else 'Your portfolio is well-balanced'}.
"""

        structured_data = {
            'type': 'risk_analysis',
            'volatility': float(cache.volatility) if cache.volatility else None,
            'sharpe_ratio': float(cache.sharpe_ratio) if cache.sharpe_ratio else None,
            'max_drawdown': float(cache.max_drawdown) if cache.max_drawdown else None,
        }

        return response.strip(), structured_data

    @staticmethod
    def analyze_allocation(portfolio):
        """Analyze asset allocation."""
        allocation = AnalyticsService.calculate_asset_allocation(portfolio)
        sorted_alloc = sorted(allocation.items(), key=lambda x: x[1], reverse=True)

        response = "Your asset allocation:\n"
        for symbol, percentage in sorted_alloc[:10]:
            response += f"• {symbol}: {percentage:.1f}%\n"

        top_3 = sorted_alloc[:3]
        if top_3:
            concentration = sum(pct for _, pct in top_3)
            response += f"\nTop 3 holdings represent {concentration:.1f}% of portfolio."
            if concentration > 60:
                response += " Consider diversifying."

        structured_data = {
            'type': 'allocation',
            'allocation': allocation
        }

        return response.strip(), structured_data

    @staticmethod
    def suggest_rebalancing(portfolio):
        """Suggest portfolio rebalancing."""
        target_allocation = {
            'AAPL': 15,
            'MSFT': 12,
            'GOOG': 10,
            'BTC': 5,
            'ETH': 3,
        }

        suggestions = PortfolioService.rebalance_suggestion(portfolio, target_allocation)

        if not suggestions:
            return "Your portfolio is well-balanced! No rebalancing needed.", {}

        response = "Suggested rebalancing actions:\n"
        for sugg in suggestions:
            action = sugg['action'].upper()
            amount = sugg['amount_needed']
            response += f"• {action} ${abs(amount):,.2f} of {sugg['symbol']}\n"

        structured_data = {
            'type': 'rebalancing',
            'suggestions': suggestions
        }

        return response.strip(), structured_data

    @staticmethod
    def analyze_performance(portfolio):
        """Analyze portfolio performance."""
        cache = portfolio.analytics_cache

        response = f"""
Your portfolio performance:
• Total Return: {cache.total_return:.2f}%
• YTD Return: {cache.ytd_return:.2f}%
• CAGR: {cache.cagr:.2f}%

Overall performance is {'strong' if cache.total_return > 15 else 'good' if cache.total_return > 0 else 'needs attention'}.
"""

        structured_data = {
            'type': 'performance',
            'total_return': float(cache.total_return) if cache.total_return else None,
            'ytd_return': float(cache.ytd_return) if cache.ytd_return else None,
            'cagr': float(cache.cagr) if cache.cagr else None,
        }

        return response.strip(), structured_data

    @staticmethod
    def show_help():
        """Show help information."""
        response = """
I can help you with:
• Portfolio Analysis - Ask about your portfolio summary
• Risk Assessment - Check volatility, Sharpe ratio, drawdown
• Asset Allocation - See how your assets are distributed
• Rebalancing - Get suggestions for portfolio rebalancing
• Performance - Review your returns and CAGR
• Market Trends - Get insights on current market conditions

Just ask me anything about your investments!
"""
        return response.strip(), {'type': 'help'}

    @staticmethod
    def general_response(message):
        """General response for unrecognized intent."""
        response = """
I didn't quite understand that. Here's what I can help with:
• "Show me my portfolio"
• "How's my portfolio performing?"
• "What's my risk level?"
• "Suggest rebalancing"
• "How are my assets allocated?"

Feel free to ask!
"""
        return response.strip(), {'type': 'general'}

