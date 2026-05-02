"""
Report Service - PDF and CSV report generation.
"""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import csv
from datetime import datetime
from apps.reports.models import Report
from apps.portfolio.models import Transaction, Asset
from apps.analytics.services import AnalyticsService
import os


class ReportService:
    """
    Service for generating portfolio reports (PDF, CSV).
    """

    @staticmethod
    def generate_performance_report(portfolio, start_date, end_date):
        """
        Generate performance report for date range.
        """
        transactions = Transaction.objects.filter(
            portfolio=portfolio,
            transaction_date__gte=start_date,
            transaction_date__lte=end_date
        ).order_by('transaction_date')

        # Calculate metrics for period
        total_bought = sum(t.total_amount for t in transactions if t.transaction_type == 'buy')
        total_sold = sum(t.total_amount for t in transactions if t.transaction_type == 'sell')
        net_invested = total_bought - total_sold

        current_value = AnalyticsService.calculate_total_value(portfolio)
        profit_loss = AnalyticsService.calculate_profit_loss(portfolio)

        report_data = {
            'report_type': 'performance',
            'portfolio_name': portfolio.name,
            'user_email': portfolio.user.email,
            'period': f"{start_date} to {end_date}",
            'total_transactions': transactions.count(),
            'total_bought': float(total_bought),
            'total_sold': float(total_sold),
            'net_invested': float(net_invested),
            'current_value': float(current_value),
            'profit_loss': float(profit_loss),
            'profit_loss_percent': float(
                (profit_loss / net_invested * 100) if net_invested != 0 else 0
            ),
            'transactions': [
                {
                    'date': str(t.transaction_date),
                    'type': t.transaction_type,
                    'symbol': t.asset.symbol,
                    'quantity': float(t.quantity),
                    'price': float(t.price),
                    'total': float(t.total_amount),
                }
                for t in transactions
            ],
            'metrics': {
                'volatility': float(portfolio.volatility) if portfolio.volatility else None,
                'sharpe_ratio': float(portfolio.sharpe_ratio) if portfolio.sharpe_ratio else None,
                'max_drawdown': float(portfolio.max_drawdown) if portfolio.max_drawdown else None,
            }
        }

        return report_data

    @staticmethod
    def generate_holding_report(portfolio):
        """
        Generate holding analysis report.
        """
        assets = portfolio.assets.all()

        report_data = {
            'report_type': 'holding',
            'portfolio_name': portfolio.name,
            'user_email': portfolio.user.email,
            'generated_at': datetime.now().isoformat(),
            'total_value': float(portfolio.total_value),
            'total_invested': float(portfolio.total_invested),
            'total_profit_loss': float(portfolio.total_profit_loss),
            'holdings': [
                {
                    'symbol': a.symbol,
                    'asset_type': a.asset_type,
                    'quantity': float(a.quantity),
                    'buy_price': float(a.buy_price),
                    'current_price': float(a.current_price) if a.current_price else None,
                    'cost_basis': float(a.cost_basis),
                    'current_value': float(a.current_value),
                    'profit_loss': float(a.profit_loss),
                    'profit_loss_percent': float(a.profit_loss_percent),
                    'allocation_percent': float(a.allocation_percent),
                }
                for a in assets
            ]
        }

        return report_data

    @staticmethod
    def export_to_pdf(report_data):
        """
        Export report data to PDF file.
        """
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#7dd3fc'),
            spaceAfter=30,
            alignment=1
        )
        story.append(Paragraph("Glacier Finance - Portfolio Report", title_style))
        story.append(Spacer(1, 0.5*inch))

        # Summary
        summary_data = [
            ['Metric', 'Value'],
            ['Portfolio', report_data.get('portfolio_name', 'N/A')],
            ['User', report_data.get('user_email', 'N/A')],
            ['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ]

        if 'current_value' in report_data:
            summary_data.append(['Total Value', f"${report_data['current_value']:,.2f}"])

        if 'profit_loss' in report_data:
            summary_data.append(['Total P&L', f"${report_data['profit_loss']:,.2f}"])

        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7dd3fc')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#0f1524')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))

        story.append(summary_table)
        story.append(Spacer(1, 0.5*inch))

        # Holdings table (if present)
        if 'holdings' in report_data:
            story.append(Paragraph("Holdings", styles['Heading2']))
            holdings_data = [['Symbol', 'Type', 'Quantity', 'Current Value', 'P&L %', 'Allocation']]

            for holding in report_data['holdings']:
                holdings_data.append([
                    holding['symbol'],
                    holding['asset_type'],
                    f"{holding['quantity']:.4f}",
                    f"${holding['current_value']:,.2f}",
                    f"{holding['profit_loss_percent']:+.2f}%",
                    f"{holding['allocation_percent']:.1f}%",
                ])

            holdings_table = Table(holdings_data, colWidths=[1*inch, 1*inch, 1.2*inch, 1.2*inch, 1*inch, 1*inch])
            holdings_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7dd3fc')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#0f1524')),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))

            story.append(holdings_table)

        # Build PDF
        doc.build(story)
        pdf_buffer.seek(0)
        return pdf_buffer

    @staticmethod
    def export_to_csv(report_data):
        """
        Export report data to CSV file.
        """
        csv_buffer = BytesIO()
        text_buffer = csv_buffer.write

        writer = csv.writer(csv_buffer.getvalue().decode())

        # Write header
        writer.writerow(['Glacier Finance - Portfolio Report'])
        writer.writerow(['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])

        # Write summary
        writer.writerow(['Portfolio', report_data.get('portfolio_name', 'N/A')])
        writer.writerow(['User', report_data.get('user_email', 'N/A')])
        writer.writerow([])

        # Write holdings (if present)
        if 'holdings' in report_data:
            writer.writerow(['Symbol', 'Type', 'Quantity', 'Buy Price', 'Current Price', 'Cost Basis', 'Current Value', 'P&L', 'P&L %', 'Allocation %'])
            for holding in report_data['holdings']:
                writer.writerow([
                    holding['symbol'],
                    holding['asset_type'],
                    holding['quantity'],
                    holding['buy_price'],
                    holding['current_price'],
                    holding['cost_basis'],
                    holding['current_value'],
                    holding['profit_loss'],
                    holding['profit_loss_percent'],
                    holding['allocation_percent'],
                ])

        csv_buffer.seek(0)
        return csv_buffer

    @staticmethod
    def create_report(portfolio, report_type, start_date, end_date, include_assets=None):
        """
        Create and store report in database.
        """
        if report_type == 'performance':
            report_data = ReportService.generate_performance_report(portfolio, start_date, end_date)
        elif report_type == 'holding':
            report_data = ReportService.generate_holding_report(portfolio)
        else:
            report_data = ReportService.generate_holding_report(portfolio)

        report = Report.objects.create(
            user=portfolio.user,
            portfolio=portfolio,
            report_type=report_type,
            title=f"{report_type.title()} Report - {start_date} to {end_date}",
            start_date=start_date,
            end_date=end_date,
            json_data=report_data,
            status='completed',
            generated_at=datetime.now()
        )

        return report

    @staticmethod
    def schedule_recurring_report(user, report_type, frequency='monthly'):
        """
        Schedule recurring report generation.
        TODO: Implement with Celery beat
        """
        pass

