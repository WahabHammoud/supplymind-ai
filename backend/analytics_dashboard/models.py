from django.db import models
from django.utils import timezone
import json


class AnalyticsKPI(models.Model):
    """Key Performance Indicators for supply chain analytics"""
    name = models.CharField(max_length=100, unique=True)
    value = models.FloatField()
    unit = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=50)  # 'inventory', 'orders', 'risk', 'financial'
    description = models.TextField(blank=True)
    target_value = models.FloatField(null=True, blank=True)
    is_percentage = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name}: {self.value} {self.unit}"

    @property
    def status(self):
        """Return KPI status based on target"""
        if self.target_value is None:
            return 'neutral'
        if self.is_percentage:
            percentage = (self.value / self.target_value) * 100
            if percentage >= 95:
                return 'good'
            elif percentage >= 85:
                return 'warning'
            else:
                return 'critical'
        else:
            if self.value >= self.target_value * 0.95:
                return 'good'
            elif self.value >= self.target_value * 0.85:
                return 'warning'
            else:
                return 'critical'


class AnalyticsMetric(models.Model):
    """Time-series metrics for charts and trends"""
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    value = models.FloatField()
    timestamp = models.DateTimeField(default=timezone.now)
    period = models.CharField(max_length=20)  # 'daily', 'weekly', 'monthly'
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['name', 'category', 'timestamp']),
            models.Index(fields=['period', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.name} - {self.value} ({self.timestamp})"


class AIServiceStatus(models.Model):
    """Status and health of AI services"""
    SERVICE_TYPES = [
        ('ollama', 'Ollama AI Service'),
        ('copilot', 'AI Copilot'),
        ('anomaly_detection', 'Anomaly Detection'),
        ('risk_analytics', 'Risk Analytics'),
    ]

    service_name = models.CharField(max_length=50, choices=SERVICE_TYPES, unique=True)
    status = models.CharField(max_length=20, default='unknown')  # 'healthy', 'degraded', 'down', 'unknown'
    last_check = models.DateTimeField(auto_now=True)
    response_time = models.FloatField(null=True, blank=True)  # in milliseconds
    error_message = models.TextField(blank=True)
    version = models.CharField(max_length=50, blank=True)
    uptime_percentage = models.FloatField(default=0.0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['service_name']

    def __str__(self):
        return f"{self.service_name}: {self.status}"

    @property
    def is_healthy(self):
        return self.status == 'healthy'

    @property
    def status_color(self):
        status_colors = {
            'healthy': 'green',
            'degraded': 'yellow',
            'down': 'red',
            'unknown': 'gray'
        }
        return status_colors.get(self.status, 'gray')


class AIPerformanceStats(models.Model):
    """Performance statistics for AI services"""
    service_name = models.CharField(max_length=50)
    total_queries = models.IntegerField(default=0)
    successful_queries = models.IntegerField(default=0)
    failed_queries = models.IntegerField(default=0)
    average_response_time = models.FloatField(default=0.0)  # in seconds
    peak_response_time = models.FloatField(default=0.0)
    date = models.DateField(default=timezone.now)
    hour = models.IntegerField(default=0)  # 0-23 for hourly stats

    class Meta:
        ordering = ['-date', '-hour']
        unique_together = ['service_name', 'date', 'hour']

    def __str__(self):
        return f"{self.service_name} - {self.date} {self.hour}:00"

    @property
    def success_rate(self):
        if self.total_queries == 0:
            return 0.0
        return (self.successful_queries / self.total_queries) * 100


class AIActivityLog(models.Model):
    """Log of AI service activities and interactions"""
    ACTIVITY_TYPES = [
        ('query', 'User Query'),
        ('response', 'AI Response'),
        ('error', 'Error'),
        ('status_check', 'Status Check'),
        ('model_load', 'Model Load'),
    ]

    service_name = models.CharField(max_length=50)
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    message = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)
    user_id = models.CharField(max_length=100, blank=True)
    session_id = models.CharField(max_length=100, blank=True)
    response_time = models.FloatField(null=True, blank=True)
    success = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['service_name', 'timestamp']),
            models.Index(fields=['activity_type', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.service_name} - {self.activity_type} - {self.timestamp}"


class DashboardSettings(models.Model):
    """User dashboard preferences and settings"""
    user_id = models.CharField(max_length=100, unique=True)
    settings = models.JSONField(default=dict)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dashboard settings for {self.user_id}"


class RealTimeMetric(models.Model):
    """Real-time metrics for live dashboard updates"""
    name = models.CharField(max_length=100, unique=True)
    value = models.FloatField()
    unit = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=50)
    last_updated = models.DateTimeField(auto_now=True)
    update_frequency = models.IntegerField(default=30)  # seconds

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name}: {self.value} {self.unit}"

    @property
    def is_stale(self):
        """Check if metric is stale based on update frequency"""
        return (timezone.now() - self.last_updated).seconds > self.update_frequency
