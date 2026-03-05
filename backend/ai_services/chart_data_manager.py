"""
MongoDB models for dynamic chart data and AI insights
"""

from datetime import datetime, timedelta
from pymongo.collection import Collection
from typing import List, Dict, Any
import random
from api.mongo import get_db


class ChartDataManager:
    """Manager for chart data stored in MongoDB"""

    def __init__(self):
        self.db = get_db()
        self.inventory_collection = self.db.inventory_data
        self.orders_collection = self.db.orders_data
        self.revenue_collection = self.db.revenue_data
        self.ai_insights_collection = self.db.ai_insights

    def initialize_collections(self):
        """Initialize collections with sample data if empty"""
        if self.inventory_collection.count_documents({}) == 0:
            self._seed_inventory_data()
        if self.orders_collection.count_documents({}) == 0:
            self._seed_orders_data()
        if self.revenue_collection.count_documents({}) == 0:
            self._seed_revenue_data()
        if self.ai_insights_collection.count_documents({}) == 0:
            self._seed_ai_insights()

    def _seed_inventory_data(self):
        """Seed inventory data for the past 90 days"""
        now = datetime.now()
        base_inventory = 12000

        for i in range(90):
            timestamp = now - timedelta(days=89-i)
            # Simulate realistic inventory fluctuations
            trend = (i / 90) * 1000  # slight upward trend
            seasonal = (i % 7) * 200  # weekly pattern
            random_factor = random.randint(-800, 1200)

            inventory_level = base_inventory + trend + seasonal + random_factor
            inventory_level = max(8000, min(18000, inventory_level))  # clamp to realistic range

            self.inventory_collection.insert_one({
                'timestamp': timestamp,
                'inventory': round(inventory_level),
                'date': timestamp.date().isoformat(),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'created_at': now
            })

    def _seed_orders_data(self):
        """Seed orders data for the past 90 days"""
        now = datetime.now()

        for i in range(90):
            timestamp = now - timedelta(days=89-i)

            # Simulate order patterns (higher on weekdays, lower on weekends)
            base_orders = 100
            weekday_boost = 30 if timestamp.weekday() < 5 else -20
            trend = (i / 90) * 50  # slight upward trend
            random_factor = random.randint(-30, 50)

            orders = base_orders + weekday_boost + trend + random_factor
            orders = max(20, min(250, orders))  # clamp to realistic range

            self.orders_collection.insert_one({
                'timestamp': timestamp,
                'orders': round(orders),
                'date': timestamp.date().isoformat(),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'created_at': now
            })

    def _seed_revenue_data(self):
        """Seed revenue data for the past 90 days"""
        now = datetime.now()

        for i in range(90):
            timestamp = now - timedelta(days=89-i)

            # Revenue correlates with orders but with pricing variations
            orders_doc = self.orders_collection.find_one({'date': timestamp.date().isoformat()})
            orders = orders_doc['orders'] if orders_doc else 100

            avg_order_value = 800 + random.randint(-200, 400)  # $800 avg order value with variation
            revenue = orders * avg_order_value

            self.revenue_collection.insert_one({
                'timestamp': timestamp,
                'revenue': round(revenue),
                'orders': orders,
                'avg_order_value': avg_order_value,
                'date': timestamp.date().isoformat(),
                'hour': timestamp.hour,
                'day_of_week': timestamp.weekday(),
                'created_at': now
            })

    def _seed_ai_insights(self):
        """Seed AI insights and recommendations"""
        insights = [
            {
                'type': 'inventory_optimization',
                'title': 'Inventory Optimization Opportunity',
                'description': 'AI detected potential 15% inventory reduction without affecting service levels',
                'impact': 'high',
                'confidence': 0.87,
                'recommendation': 'Consider reducing safety stock for SKU-001 by 20 units',
                'timestamp': datetime.now() - timedelta(hours=2),
                'data': {'potential_savings': 25000, 'affected_skus': ['SKU-001', 'SKU-003']}
            },
            {
                'type': 'demand_forecast',
                'title': 'Demand Spike Prediction',
                'description': 'AI predicts 35% increase in orders for next week based on seasonal patterns',
                'impact': 'high',
                'confidence': 0.92,
                'recommendation': 'Increase inventory levels for seasonal items by 25%',
                'timestamp': datetime.now() - timedelta(hours=4),
                'data': {'predicted_increase': 35, 'affected_categories': ['seasonal', 'electronics']}
            },
            {
                'type': 'supplier_performance',
                'title': 'Supplier Performance Alert',
                'description': 'Supplier XYZ delivery time increased by 40% this month',
                'impact': 'medium',
                'confidence': 0.78,
                'recommendation': 'Consider alternative suppliers or renegotiate SLA',
                'timestamp': datetime.now() - timedelta(hours=6),
                'data': {'supplier': 'XYZ Corp', 'delay_increase': 40, 'affected_orders': 23}
            },
            {
                'type': 'pricing_optimization',
                'title': 'Dynamic Pricing Opportunity',
                'description': 'AI suggests 8% price increase for premium products',
                'impact': 'medium',
                'confidence': 0.71,
                'recommendation': 'Implement gradual price adjustment to maximize revenue',
                'timestamp': datetime.now() - timedelta(hours=8),
                'data': {'suggested_increase': 8, 'potential_revenue_gain': 45000}
            }
        ]

        for insight in insights:
            self.ai_insights_collection.insert_one(insight)

    def get_chart_data(self, period: str = '7d') -> Dict[str, Any]:
        """Get aggregated chart data for the specified period"""
        now = datetime.now()

        if period == '24h':
            start_date = now - timedelta(hours=24)
            group_by = {'$hour': '$timestamp'}
            date_format = '%H:%M'
        elif period == '7d':
            start_date = now - timedelta(days=7)
            group_by = {'$dateToString': {'format': '%Y-%m-%d', 'date': '$timestamp'}}
            date_format = '%a'
        elif period == '30d':
            start_date = now - timedelta(days=30)
            group_by = {'$dateToString': {'format': '%d %b', 'date': '$timestamp'}}
            date_format = '%d %b'
        else:  # 90d
            start_date = now - timedelta(days=90)
            group_by = {'$isoWeek': '$timestamp'}
            date_format = 'Week %V'

        # Aggregate inventory data
        inventory_pipeline = [
            {'$match': {'timestamp': {'$gte': start_date}}},
            {'$group': {
                '_id': group_by,
                'inventory': {'$avg': '$inventory'},
                'timestamp': {'$first': '$timestamp'}
            }},
            {'$sort': {'timestamp': 1}}
        ]

        # Aggregate orders data
        orders_pipeline = [
            {'$match': {'timestamp': {'$gte': start_date}}},
            {'$group': {
                '_id': group_by,
                'orders': {'$sum': '$orders'},
                'timestamp': {'$first': '$timestamp'}
            }},
            {'$sort': {'timestamp': 1}}
        ]

        # Aggregate revenue data
        revenue_pipeline = [
            {'$match': {'timestamp': {'$gte': start_date}}},
            {'$group': {
                '_id': group_by,
                'revenue': {'$sum': '$revenue'},
                'timestamp': {'$first': '$timestamp'}
            }},
            {'$sort': {'timestamp': 1}}
        ]

        inventory_data = list(self.inventory_collection.aggregate(inventory_pipeline))
        orders_data = list(self.orders_collection.aggregate(orders_pipeline))
        revenue_data = list(self.revenue_collection.aggregate(revenue_pipeline))

        # Format data for frontend
        data_points = []
        for i in range(len(inventory_data)):
            label = self._format_label(inventory_data[i]['timestamp'], date_format)
            data_points.append({
                'label': label,
                'inventory': round(inventory_data[i]['inventory']),
                'orders': round(orders_data[i]['orders']) if i < len(orders_data) else 0,
                'revenue': round(revenue_data[i]['revenue']) if i < len(revenue_data) else 0
            })

        if not data_points:
            # If no data, create some sample points
            data_points = self._generate_sample_data(period)

        # Calculate trends and stats
        inventory_values = [p['inventory'] for p in data_points]
        order_values = [p['orders'] for p in data_points]
        revenue_values = [p['revenue'] for p in data_points]

        chart_data = {
            'inventoryTrends': {
                'data': data_points,
                'current': inventory_values[-1] if inventory_values else 0,
                'previous': inventory_values[0] if inventory_values else 0,
                'change': round(((inventory_values[-1] - inventory_values[0]) / max(inventory_values[0], 1)) * 100, 1) if inventory_values else 0,
                'average': round(sum(inventory_values) / len(inventory_values), 0) if inventory_values else 0
            },
            'orderVolume': {
                'data': data_points,
                'current': order_values[-1] if order_values else 0,
                'previous': order_values[0] if order_values else 0,
                'change': round(((order_values[-1] - order_values[0]) / max(order_values[0], 1)) * 100, 1) if order_values else 0,
                'average': round(sum(order_values) / len(order_values), 0) if order_values else 0,
                'total': sum(order_values) if order_values else 0
            },
            'revenueTrends': {
                'data': data_points,
                'current': revenue_values[-1] if revenue_values else 0,
                'previous': revenue_values[0] if revenue_values else 0,
                'change': round(((revenue_values[-1] - revenue_values[0]) / max(revenue_values[0], 1)) * 100, 1) if revenue_values else 0,
                'average': round(sum(revenue_values) / len(revenue_values), 0) if revenue_values else 0,
                'total': sum(revenue_values) if revenue_values else 0
            },
            'period': period,
            'lastUpdated': datetime.now().isoformat()
        }

        return chart_data

    def _format_label(self, timestamp: datetime, format_str: str) -> str:
        """Format timestamp according to the specified format"""
        try:
            return timestamp.strftime(format_str)
        except:
            return str(timestamp.date())

    def _generate_sample_data(self, period: str) -> List[Dict]:
        """Generate sample data if database is empty"""
        now = datetime.now()
        data_points = []

        if period == '24h':
            for i in range(24):
                time_point = now - timedelta(hours=23-i)
                data_points.append({
                    'label': time_point.strftime('%H:%M'),
                    'inventory': 12000 + random.randint(-500, 800),
                    'orders': random.randint(20, 80),
                    'revenue': random.randint(15000, 45000)
                })
        elif period == '7d':
            for i in range(7):
                time_point = now - timedelta(days=6-i)
                data_points.append({
                    'label': time_point.strftime('%a'),
                    'inventory': 12000 + random.randint(-800, 1200),
                    'orders': random.randint(80, 150),
                    'revenue': random.randint(80000, 180000)
                })
        elif period == '30d':
            for i in range(30):
                time_point = now - timedelta(days=29-i)
                data_points.append({
                    'label': time_point.strftime('%d %b'),
                    'inventory': 12000 + random.randint(-1000, 1500),
                    'orders': random.randint(60, 180),
                    'revenue': random.randint(60000, 220000)
                })
        else:  # 90d
            for i in range(12):
                time_point = now - timedelta(weeks=11-i)
                data_points.append({
                    'label': f'Week {i+1}',
                    'inventory': 12000 + random.randint(-1500, 2000),
                    'orders': random.randint(400, 900),
                    'revenue': random.randint(400000, 900000)
                })

        return data_points

    def add_inventory_record(self, inventory: int, timestamp: datetime = None):
        """Add a new inventory record"""
        if timestamp is None:
            timestamp = datetime.now()

        self.inventory_collection.insert_one({
            'timestamp': timestamp,
            'inventory': inventory,
            'date': timestamp.date().isoformat(),
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'created_at': datetime.now()
        })

    def add_order_record(self, orders: int, timestamp: datetime = None):
        """Add a new order record"""
        if timestamp is None:
            timestamp = datetime.now()

        self.orders_collection.insert_one({
            'timestamp': timestamp,
            'orders': orders,
            'date': timestamp.date().isoformat(),
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'created_at': datetime.now()
        })

    def add_revenue_record(self, revenue: int, orders: int, timestamp: datetime = None):
        """Add a new revenue record"""
        if timestamp is None:
            timestamp = datetime.now()

        avg_order_value = revenue / orders if orders > 0 else 0

        self.revenue_collection.insert_one({
            'timestamp': timestamp,
            'revenue': revenue,
            'orders': orders,
            'avg_order_value': avg_order_value,
            'date': timestamp.date().isoformat(),
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'created_at': datetime.now()
        })

    def get_ai_insights(self, limit: int = 5) -> List[Dict]:
        """Get latest AI insights"""
        return list(self.ai_insights_collection.find(
            {},
            {'_id': 0}
        ).sort('timestamp', -1).limit(limit))

    def add_ai_insight(self, insight: Dict):
        """Add a new AI insight"""
        insight['timestamp'] = datetime.now()
        self.ai_insights_collection.insert_one(insight)


# Global instance
chart_data_manager = ChartDataManager()
