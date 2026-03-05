from django.core.management.base import BaseCommand
from django.utils import timezone
from analytics_dashboard.models import (
    AnalyticsKPI, AnalyticsMetric, AIServiceStatus,
    AIPerformanceStats, AIActivityLog, RealTimeMetric
)
from datetime import timedelta
import random


class Command(BaseCommand):
    help = 'Seed the database with sample analytics and dashboard data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset all data before seeding',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Resetting analytics dashboard data...')
            AnalyticsKPI.objects.all().delete()
            AnalyticsMetric.objects.all().delete()
            AIServiceStatus.objects.all().delete()
            AIPerformanceStats.objects.all().delete()
            AIActivityLog.objects.all().delete()
            RealTimeMetric.objects.all().delete()

        self.stdout.write('Seeding analytics dashboard data...')

        # Create sample KPIs
        self.create_sample_kpis()

        # Create sample metrics
        self.create_sample_metrics()

        # Create AI service statuses
        self.create_ai_service_statuses()

        # Create performance stats
        self.create_performance_stats()

        # Create activity logs
        self.create_activity_logs()

        # Create real-time metrics
        self.create_real_time_metrics()

        self.stdout.write(
            self.style.SUCCESS('Successfully seeded analytics dashboard data!')
        )

    def create_sample_kpis(self):
        """Create sample KPIs for different categories"""
        kpis_data = [
            # Inventory KPIs
            {
                'name': 'Total Inventory Value',
                'value': 2456789.50,
                'unit': '$',
                'category': 'inventory',
                'description': 'Total value of all inventory items',
                'target_value': 2500000.00,
                'is_percentage': False,
            },
            {
                'name': 'Inventory Turnover',
                'value': 4.2,
                'unit': 'turns',
                'category': 'inventory',
                'description': 'How many times inventory is sold and replaced',
                'target_value': 5.0,
                'is_percentage': False,
            },
            {
                'name': 'Stockout Rate',
                'value': 2.1,
                'unit': '%',
                'category': 'inventory',
                'description': 'Percentage of time items are out of stock',
                'target_value': 1.0,
                'is_percentage': True,
            },

            # Order KPIs
            {
                'name': 'Order Fulfillment Rate',
                'value': 97.8,
                'unit': '%',
                'category': 'orders',
                'description': 'Percentage of orders fulfilled on time',
                'target_value': 98.0,
                'is_percentage': True,
            },
            {
                'name': 'Average Order Value',
                'value': 1250.75,
                'unit': '$',
                'category': 'orders',
                'description': 'Average value of customer orders',
                'target_value': 1300.00,
                'is_percentage': False,
            },

            # Risk KPIs
            {
                'name': 'Supplier Risk Score',
                'value': 3.2,
                'unit': '/10',
                'category': 'risk',
                'description': 'Average risk score across all suppliers',
                'target_value': 2.5,
                'is_percentage': False,
            },
            {
                'name': 'Demand Variability',
                'value': 15.3,
                'unit': '%',
                'category': 'risk',
                'description': 'Coefficient of variation in demand',
                'target_value': 12.0,
                'is_percentage': True,
            },

            # Financial KPIs
            {
                'name': 'Supply Chain Cost',
                'value': 8.5,
                'unit': '%',
                'category': 'financial',
                'description': 'Supply chain costs as percentage of sales',
                'target_value': 7.5,
                'is_percentage': True,
            },
            {
                'name': 'Cash-to-Cash Cycle',
                'value': 28,
                'unit': 'days',
                'category': 'financial',
                'description': 'Time from cash outflow to inflow',
                'target_value': 25,
                'is_percentage': False,
            },
        ]

        for kpi_data in kpis_data:
            kpi, created = AnalyticsKPI.objects.get_or_create(
                name=kpi_data['name'],
                defaults=kpi_data
            )
            if created:
                self.stdout.write(f'Created KPI: {kpi.name}')

    def create_sample_metrics(self):
        """Create sample time-series metrics for charts"""
        categories = ['inventory_levels', 'order_volume', 'demand_forecast', 'supplier_performance']

        for category in categories:
            # Create metrics for the last 30 days
            for i in range(30):
                date = timezone.now() - timedelta(days=i)
                value = random.uniform(50, 150)  # Random value between 50-150

                # Add some trend to make it more realistic
                if category == 'inventory_levels':
                    value += random.uniform(-10, 10)
                elif category == 'order_volume':
                    value += random.uniform(-20, 20)
                elif category == 'demand_forecast':
                    value += random.uniform(-15, 15)
                else:  # supplier_performance
                    value = min(100, max(0, value))  # Keep between 0-100

                AnalyticsMetric.objects.get_or_create(
                    name=f'Sample {category.replace("_", " ").title()}',
                    category=category,
                    timestamp=date,
                    defaults={
                        'value': round(value, 2),
                        'period': 'daily',
                        'metadata': {'source': 'sample_data'}
                    }
                )

        self.stdout.write('Created sample metrics for charts')

    def create_ai_service_statuses(self):
        """Create AI service status records"""
        services_data = [
            {
                'service_name': 'ollama',
                'status': 'healthy',
                'version': '0.1.0',
                'uptime_percentage': 98.5,
            },
            {
                'service_name': 'copilot',
                'status': 'healthy',
                'version': '1.0.0',
                'uptime_percentage': 99.2,
            },
            {
                'service_name': 'anomaly_detection',
                'status': 'healthy',
                'version': '1.0.0',
                'uptime_percentage': 97.8,
            },
            {
                'service_name': 'risk_analytics',
                'status': 'degraded',
                'version': '1.0.0',
                'uptime_percentage': 89.3,
                'error_message': 'High memory usage detected',
            },
        ]

        for service_data in services_data:
            service, created = AIServiceStatus.objects.get_or_create(
                service_name=service_data['service_name'],
                defaults=service_data
            )
            if created:
                self.stdout.write(f'Created AI service: {service.service_name}')

    def create_performance_stats(self):
        """Create sample performance statistics"""
        services = ['ollama', 'copilot', 'anomaly_detection', 'risk_analytics']

        for service in services:
            # Create stats for the last 24 hours
            for hour in range(24):
                total_queries = random.randint(10, 100)
                successful_queries = int(total_queries * random.uniform(0.85, 0.99))
                failed_queries = total_queries - successful_queries
                avg_response_time = random.uniform(0.5, 3.0)

                AIPerformanceStats.objects.get_or_create(
                    service_name=service,
                    date=timezone.now().date(),
                    hour=hour,
                    defaults={
                        'total_queries': total_queries,
                        'successful_queries': successful_queries,
                        'failed_queries': failed_queries,
                        'average_response_time': avg_response_time,
                        'peak_response_time': avg_response_time * random.uniform(1.2, 2.0),
                    }
                )

        self.stdout.write('Created sample performance statistics')

    def create_activity_logs(self):
        """Create sample AI activity logs"""
        activities = [
            ('ollama', 'response', 'Generated supply chain analysis for Q4 forecast'),
            ('copilot', 'query', 'User asked about inventory optimization strategies'),
            ('anomaly_detection', 'query', 'Detected unusual order patterns'),
            ('risk_analytics', 'response', 'Completed supplier risk assessment'),
            ('ollama', 'error', 'Model loading timeout'),
            ('copilot', 'response', 'Provided demand forecasting insights'),
        ]

        for i, (service, activity_type, message) in enumerate(activities):
            # Create activities over the last few hours
            timestamp = timezone.now() - timedelta(hours=i % 6)

            AIActivityLog.objects.get_or_create(
                service_name=service,
                activity_type=activity_type,
                message=message,
                timestamp=timestamp,
                defaults={
                    'user_id': f'user_{random.randint(1, 10)}',
                    'session_id': f'session_{random.randint(1000, 9999)}',
                    'response_time': random.uniform(0.5, 5.0) if activity_type in ['response', 'query'] else None,
                    'success': random.choice([True, True, True, False]),  # 75% success rate
                    'metadata': {'sample': True}
                }
            )

        self.stdout.write('Created sample activity logs')

    def create_real_time_metrics(self):
        """Create real-time metrics for live dashboard updates"""
        metrics_data = [
            {
                'name': 'Active Users',
                'value': random.randint(5, 25),
                'unit': 'users',
                'category': 'users',
                'update_frequency': 30,
            },
            {
                'name': 'System Load',
                'value': round(random.uniform(15, 85), 1),
                'unit': '%',
                'category': 'system',
                'update_frequency': 10,
            },
            {
                'name': 'Memory Usage',
                'value': round(random.uniform(40, 90), 1),
                'unit': '%',
                'category': 'system',
                'update_frequency': 15,
            },
            {
                'name': 'Database Connections',
                'value': random.randint(2, 15),
                'unit': 'connections',
                'category': 'database',
                'update_frequency': 60,
            },
            {
                'name': 'API Requests/min',
                'value': random.randint(50, 200),
                'unit': 'requests',
                'category': 'api',
                'update_frequency': 60,
            },
        ]

        for metric_data in metrics_data:
            metric, created = RealTimeMetric.objects.get_or_create(
                name=metric_data['name'],
                defaults=metric_data
            )
            if created:
                self.stdout.write(f'Created real-time metric: {metric.name}')
