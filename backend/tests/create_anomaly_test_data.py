"""
Create test data in MongoDB that will generate 5 anomalies in each category
"""

import sys
import os
import random
from datetime import datetime, timedelta
import django

# Add backend to path
sys.path.append(os.path.dirname(__file__))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from api.mongo import get_db

def create_anomaly_test_data():
    """Create test data that will generate anomalies in all categories"""
    
    db = get_db()
    if db is None:
        print("❌ MongoDB not connected")
        return
    
    print("🚀 Creating anomaly test data...")
    print("=" * 50)
    
    # Clear existing test data
    print("\n🗑️ Clearing existing test data...")
    db.sales_orders.delete_many({})
    db.inventory_items.delete_many({})
    db.suppliers.delete_many({})
    db.supplier_kpis.delete_many({})
    db.purchase_orders.delete_many({})
    db.risk_events.delete_many({})
    
    # 1. Create demand anomalies (spikes and drops)
    print("\n📈 Creating demand anomalies...")
    base_date = datetime.now() - timedelta(days=90)
    
    # Normal demand data
    for i in range(85):
        date = base_date + timedelta(days=i)
        normal_demand = random.randint(50, 150)
        
        db.sales_orders.insert_one({
            'id': f'so_{i}',
            'customer_id': f'customer_{random.randint(1, 20)}',
            'status': 'confirmed',
            'total': normal_demand * random.randint(10, 50),
            'created_at': date.isoformat(),
            'updated_at': date.isoformat()
        })
    
    # Add 5 demand spikes (anomalies)
    spike_days = [86, 87, 88, 89, 90]
    for i, day in enumerate(spike_days):
        date = base_date + timedelta(days=day)
        spike_demand = random.randint(500, 1000)  # Much higher than normal
        
        # Create multiple orders on spike days
        for j in range(random.randint(5, 10)):
            db.sales_orders.insert_one({
                'id': f'so_spike_{i}_{j}',
                'customer_id': f'customer_{random.randint(1, 20)}',
                'status': 'confirmed',
                'total': spike_demand * random.randint(10, 50),
                'created_at': date.isoformat(),
                'updated_at': date.isoformat()
            })
    
    # 2. Create inventory anomalies (stockouts and overstocks)
    print("\n📦 Creating inventory anomalies...")
    
    # Create 5 stockout risks
    for i in range(5):
        db.inventory_items.insert_one({
            'product_id': f'product_stockout_{i}',
            'product_name': f'Critical Product {i}',
            'product_sku': f'STOCK-{i}',
            'warehouse_id': f'wh_main',
            'warehouse_name': 'Main Warehouse',
            'quantity': random.randint(0, 5),  # Critical low stock
            'minimum_stock_level': 50,
            'maximum_stock_level': 200,
            'reorder_point': 20,
            'is_tracked': True,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        })
    
    # Create 5 overstock situations
    for i in range(5):
        db.inventory_items.insert_one({
            'product_id': f'product_overstock_{i}',
            'product_name': f'Overstocked Product {i}',
            'product_sku': f'OVER-{i}',
            'warehouse_id': f'wh_main',
            'warehouse_name': 'Main Warehouse',
            'quantity': random.randint(500, 1000),  # Way too high
            'minimum_stock_level': 20,
            'maximum_stock_level': 200,
            'reorder_point': 50,
            'is_tracked': True,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        })
    
    # Create 5 obsolescence risks (old inventory)
    for i in range(5):
        db.inventory_items.insert_one({
            'product_id': f'product_old_{i}',
            'product_name': f'Obsolete Product {i}',
            'product_sku': f'OLD-{i}',
            'warehouse_id': f'wh_main',
            'warehouse_name': 'Main Warehouse',
            'quantity': random.randint(100, 300),
            'minimum_stock_level': 10,
            'maximum_stock_level': 200,
            'reorder_point': 30,
            'is_tracked': True,
            'created_at': (datetime.now() - timedelta(days=400)).isoformat(),  # Very old
            'updated_at': (datetime.now() - timedelta(days=200)).isoformat()
        })
    
    # 3. Create supplier anomalies (performance issues)
    print("\n👥 Creating supplier anomalies...")
    
    # Create 5 suppliers with poor performance
    for i in range(5):
        supplier_id = f'supplier_poor_{i}'
        db.suppliers.insert_one({
            'id': supplier_id,
            'name': f'Poor Performance Supplier {i}',
            'country': 'China',
            'city': f'City {i}',
            'category': 'Manufacturing',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        })
        
        # Create corresponding KPIs with poor metrics
        db.supplier_kpis.insert_one({
            'supplier_id': supplier_id,
            'financial_risk_score': random.randint(80, 95),  # High risk
            'dependency_ratio': random.uniform(0.8, 0.95),  # High dependency
            'on_time_delivery_rate': random.uniform(0.3, 0.6),  # Poor delivery
            'quality_score': random.uniform(0.4, 0.7),  # Poor quality
            'avg_lead_time': random.randint(20, 40),  # Long lead times
            'order_count': random.randint(10, 50),
            'total_value': random.randint(10000, 50000),
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        })
    
    # 4. Create price anomalies (spikes and drops)
    print("\n💰 Creating price anomalies...")
    
    base_date = datetime.now() - timedelta(days=60)
    
    # Normal price data
    for i in range(55):
        date = base_date + timedelta(days=i)
        normal_price = random.uniform(10, 50)
        
        for item_id in range(1, 6):
            db.purchase_orders.insert_one({
                'id': f'po_normal_{i}_{item_id}',
                'item_id': f'item_{item_id}',
                'supplier_id': f'supplier_{random.randint(1, 10)}',
                'status': 'confirmed',
                'quantity': random.randint(10, 100),
                'unit_price': normal_price,
                'total': normal_price * random.randint(10, 100),
                'created_at': date.isoformat(),
                'updated_at': date.isoformat()
            })
    
    # Add 5 price spikes
    spike_days = [55, 56, 57, 58, 59]
    for i, day in enumerate(spike_days):
        date = base_date + timedelta(days=day)
        spike_price = random.uniform(100, 200)  # Much higher than normal
        
        for item_id in range(1, 6):
            db.purchase_orders.insert_one({
                'id': f'po_spike_{i}_{item_id}',
                'item_id': f'item_{item_id}',
                'supplier_id': f'supplier_{random.randint(1, 10)}',
                'status': 'confirmed',
                'quantity': random.randint(10, 100),
                'unit_price': spike_price,
                'total': spike_price * random.randint(10, 100),
                'created_at': date.isoformat(),
                'updated_at': date.isoformat()
            })
    
    # 5. Create logistics anomalies (delivery delays)
    print("\n🚚 Creating logistics anomalies...")
    
    base_date = datetime.now() - timedelta(days=30)
    
    # Normal logistics data
    for i in range(25):
        date = base_date + timedelta(days=i)
        
        for j in range(random.randint(5, 15)):
            db.purchase_orders.insert_one({
                'id': f'log_normal_{i}_{j}',
                'item_id': f'log_item_{j}',
                'supplier_id': f'supplier_{random.randint(1, 10)}',
                'status': 'delivered',
                'quantity': random.randint(10, 100),
                'unit_price': random.uniform(10, 50),
                'total': random.uniform(100, 5000),
                'on_time_delivery': True,
                'delivery_delay_days': 0,
                'created_at': date.isoformat(),
                'updated_at': date.isoformat()
            })
    
    # Add 5 days with delivery delays
    delay_days = [25, 26, 27, 28, 29]
    for i, day in enumerate(delay_days):
        date = base_date + timedelta(days=day)
        
        for j in range(random.randint(10, 20)):
            db.purchase_orders.insert_one({
                'id': f'log_delay_{i}_{j}',
                'item_id': f'log_item_{j}',
                'supplier_id': f'supplier_{random.randint(1, 10)}',
                'status': 'delivered',
                'quantity': random.randint(10, 100),
                'unit_price': random.uniform(10, 50),
                'total': random.uniform(100, 5000),
                'on_time_delivery': False,  # Late deliveries
                'delivery_delay_days': random.randint(5, 15),  # Significant delays
                'created_at': date.isoformat(),
                'updated_at': date.isoformat()
            })
    
    # 6. Create risk events
    print("\n⚠️ Creating risk events...")
    
    risk_types = ['supply_disruption', 'quality_issue', 'financial_risk', 'logistics_delay', 'demand_surge']
    
    for i in range(25):  # 5 events per type
        risk_type = risk_types[i % 5]
        severity = random.choice(['low', 'medium', 'high', 'critical'])
        
        db.risk_events.insert_one({
            'id': f'risk_{i}',
            'type': risk_type,
            'severity': severity,
            'description': f'Test {risk_type} event {i}',
            'supplier_id': f'supplier_{random.randint(1, 10)}',
            'product_id': f'product_{random.randint(1, 10)}',
            'impact_score': random.randint(1, 100),
            'probability': random.uniform(0.1, 1.0),
            'status': 'active',
            'created_at': (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
            'updated_at': datetime.now().isoformat()
        })
    
    # Print summary
    print("\n📊 Test Data Summary:")
    print(f"  Sales Orders: {db.sales_orders.count_documents({})}")
    print(f"  Inventory Items: {db.inventory_items.count_documents({})}")
    print(f"  Suppliers: {db.suppliers.count_documents({})}")
    print(f"  Supplier KPIs: {db.supplier_kpis.count_documents({})}")
    print(f"  Purchase Orders: {db.purchase_orders.count_documents({})}")
    print(f"  Risk Events: {db.risk_events.count_documents({})}")
    
    print("\n✅ Test data created successfully!")
    print("🎯 Expected anomalies:")
    print("  - Demand: 5 spikes (statistical & ML anomalies)")
    print("  - Inventory: 5 stockouts + 5 overstocks + 5 obsolescence risks")
    print("  - Suppliers: 5 poor performance suppliers")
    print("  - Price: 5 price spikes")
    print("  - Logistics: 5 delivery delay days")
    print("  - Risk: 25 risk events (5 per type)")
    
    print("\n🚀 Run the anomaly detection API to see the results!")

if __name__ == "__main__":
    create_anomaly_test_data()
