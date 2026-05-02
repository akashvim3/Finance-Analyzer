"""
Serializers for reports app.
"""
from rest_framework import serializers
from apps.reports.models import Report
from apps.core.constants import ReportType


class ReportSerializer(serializers.ModelSerializer):
    """Serializer for Report model."""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Report
        fields = (
            'id', 'user', 'portfolio', 'report_type', 'report_type_display',
            'title', 'start_date', 'end_date', 'include_assets', 'status',
            'status_display', 'pdf_file', 'csv_file', 'generated_at',
            'expires_at', 'created_at'
        )
        read_only_fields = (
            'id', 'user', 'status', 'pdf_file', 'csv_file',
            'generated_at', 'expires_at', 'created_at'
        )


class CreateReportSerializer(serializers.Serializer):
    """Serializer for creating reports."""
    report_type = serializers.ChoiceField(choices=ReportType.choices)
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    include_assets = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=[]
    )

    def validate(self, data):
        """Validate date range."""
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError("Start date must be before end date.")
        return data

