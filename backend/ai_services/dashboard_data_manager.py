from pymongo.collection import Collection
from datetime import datetime, timedelta
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class DashboardDataManager:
    """Manages dashboard data aggregation from MongoDB collections"""

    def __init__(self, db):
        self.db = db
        self._ensure_collections()

    def _ensure_collections(self):
        """Ensure all required collections exist"""
        collections = [
            'inventory_trends',
            'order_volume',
            'revenue_trends',
            'suppliers',
            'warehouses',
            'risk_events',
            'purchase_orders'
        ]
        for collection_name in collections:
            if collection_name not in self.db.list_collection_names():
                self.db.create_collection(collection_name)
                logger.info(f"Created collection: {collection_name}")

    def initialize_collections(self):
        """Initialize collections with sample data if empty"""
        try:
            # Check if data already exists
            if self.db.inventory_trends.count_documents({}) > 0:
                return  # Already initialized

            self._seed_inventory_data()
            self._seed_supplier_data()
            self._seed_warehouse_data()
            self._seed_order_data()
            self._seed_risk_data()

            logger.info("Dashboard collections initialized with sample data")

        except Exception as e:
            logger.error(f"Error initializing dashboard collections: {e}")

    def _seed_inventory_data(self):
        """Seed inventory trends data"""
        now = datetime.now()
        inventory_data = []

        for i in range(90):
            timestamp = now - timedelta(days=89-i)
            # Simulate inventory levels with some variation
            base_inventory = 15000
            variation = (i % 7) * 200  # Weekly pattern
            random_factor = ((i * 13) % 1000) - 500  # Pseudo-random variation

            inventory_level = max(1000, base_inventory + variation + random_factor)

            inventory_data.append({
                'timestamp': timestamp,
                'inventory_level': inventory_level,
                'low_stock_items': max(0, int(inventory_level * 0.02)),  # 2% low stock
                'out_of_stock_items': max(0, int(inventory_level * 0.005)),  # 0.5% out of stock
                'total_products': 50 + (i % 10),  # Vary between 50-59 products
            })

        self.db.inventory_trends.insert_many(inventory_data)

    def _seed_supplier_data(self):
        """Seed supplier data"""
        suppliers = [
            {'id': f'supp_{i}', 'name': f'Supplier {i}', 'active': True, 'rating': 3.5 + (i % 5) * 0.3}
            for i in range(25)
        ]
        self.db.suppliers.insert_many(suppliers)

    def _seed_warehouse_data(self):
        """Seed warehouse data"""
        warehouses = [
            {'id': 'wh_1', 'name': 'Main Warehouse', 'location': 'New York', 'active': True},
            {'id': 'wh_2', 'name': 'East Coast DC', 'location': 'Virginia', 'active': True},
            {'id': 'wh_3', 'name': 'West Coast DC', 'location': 'California', 'active': True},
        ]
        self.db.warehouses.insert_many(warehouses)

    def _seed_order_data(self):
        """Seed order data"""
        now = datetime.now()
        order_data = []

        for i in range(90):
            timestamp = now - timedelta(days=89-i)
            # Simulate order volumes
            base_orders = 200
            weekday_boost = 50 if timestamp.weekday() < 5 else -30
            seasonal_boost = 20 if (i // 30) % 4 == 0 else 0  # Quarterly peaks

            total_orders = max(10, base_orders + weekday_boost + seasonal_boost + ((i * 7) % 40 - 20))

            order_data.append({
                'timestamp': timestamp,
                'total_orders': total_orders,
                'pending_orders': max(0, int(total_orders * 0.08)),  # 8% pending
                'completed_orders': int(total_orders * 0.85),
                'cancelled_orders': max(0, int(total_orders * 0.07)),
            })

        self.db.order_volume.insert_many(order_data)

    def _seed_risk_data(self):
        """Seed risk events data"""
        risks = [
            {
                'id': f'risk_{i}',
                'type': 'supply_chain' if i % 3 == 0 else 'inventory' if i % 3 == 1 else 'quality',
                'severity': 'high' if i % 5 == 0 else 'medium' if i % 3 == 0 else 'low',
                'status': 'OPEN' if i % 4 != 0 else 'INVESTIGATING' if i % 4 == 1 else 'CLOSED',
                'description': f'Risk event {i}',
                'created_at': datetime.now() - timedelta(days=i % 30)
            }
            for i in range(15)
        ]
        self.db.risk_events.insert_many(risks)

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get comprehensive dashboard statistics"""
        try:
            # Get latest inventory data
            latest_inventory = self.db.inventory_trends.find_one(
                sort=[('timestamp', -1)]
            )

            # Get supplier count
            total_suppliers = self.db.suppliers.count_documents({'active': True})

            # Get warehouse count
            total_warehouses = self.db.warehouses.count_documents({'active': True})

            # Get latest order data
            latest_orders = self.db.order_volume.find_one(
                sort=[('timestamp', -1)]
            )

            # Get active risks
            active_risks = self.db.risk_events.count_documents({
                'status': {'$in': ['OPEN', 'INVESTIGATING']}
            })

            return {
                'total_products': latest_inventory.get('total_products', 0) if latest_inventory else 0,
                'total_suppliers': total_suppliers,
                'total_warehouses': total_warehouses,
                'low_stock_items': latest_inventory.get('low_stock_items', 0) if latest_inventory else 0,
                'active_risks': active_risks,
                'pending_orders': latest_orders.get('pending_orders', 0) if latest_orders else 0,
                'last_updated': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            return {
                'total_products': 0,
                'total_suppliers': 0,
                'total_warehouses': 0,
                'low_stock_items': 0,
                'active_risks': 0,
                'pending_orders': 0,
                'error': str(e)
            }
