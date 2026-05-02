"""
ViewSets for reports app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import OrderingFilter
from django.http import FileResponse
from django.core.files.storage import default_storage

from apps.reports.models import Report
from apps.reports.serializers import ReportSerializer, CreateReportSerializer
from apps.reports.services import ReportService
from apps.portfolio.models import Portfolio


class ReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for portfolio reports.
    Generate, retrieve, and download reports.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = ReportSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ['created_at', 'report_type']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return only current user's reports."""
        return Report.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        """Generate new report."""
        serializer = CreateReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            portfolio = Portfolio.objects.get(user=request.user)
            
            report = ReportService.create_report(
                portfolio=portfolio,
                report_type=serializer.validated_data['report_type'],
                start_date=serializer.validated_data['start_date'],
                end_date=serializer.validated_data['end_date'],
                include_assets=serializer.validated_data.get('include_assets', [])
            )
            
            output_serializer = ReportSerializer(report)
            return Response(output_serializer.data, status=status.HTTP_201_CREATED)
        
        except Portfolio.DoesNotExist:
            return Response(
                {'error': 'Portfolio not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['get'])
    def download_pdf(self, request, pk=None):
        """Download report as PDF."""
        report = self.get_object()
        
        if not report.pdf_file:
            return Response(
                {'error': 'PDF not available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        file_obj = default_storage.open(report.pdf_file.name, 'rb')
        response = FileResponse(file_obj, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{report.title}.pdf"'
        return response

    @action(detail=True, methods=['get'])
    def download_csv(self, request, pk=None):
        """Download report as CSV."""
        report = self.get_object()
        
        if not report.csv_file:
            return Response(
                {'error': 'CSV not available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        file_obj = default_storage.open(report.csv_file.name, 'rb')
        response = FileResponse(file_obj, content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{report.title}.csv"'
        return response

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent reports."""
        reports = Report.objects.filter(
            user=request.user
        ).order_by('-created_at')[:10]
        serializer = ReportSerializer(reports, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get reports filtered by type."""
        report_type = request.query_params.get('type', None)
        
        if not report_type:
            return Response(
                {'error': 'Type parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reports = Report.objects.filter(
            user=request.user,
            report_type=report_type
        ).order_by('-created_at')
        
        serializer = ReportSerializer(reports, many=True)
        return Response(serializer.data)

