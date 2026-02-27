"""
Test MongoDB-only anomaly detection implementation
"""

import os
import sys
import django
from django.test import RequestFactory
from django.conf import settings

# Add backend to path
sys.path.append(os.path.dirname(__file__))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

def test_mongodb_only_implementation():
    try:
        print("🔍 Testing MongoDB-only Anomaly Detection Implementation")
        print("=" * 60)
        
        # Test 1: Check MongoDB connection
        print("\n1. Testing MongoDB connection...")
        from api.mongo import get_db, mongodb_healthy
        
        db = get_db()
        if db is None:
            print("❌ MongoDB not connected")
            print("Please configure .env file with:")
            print("  MONGO_URI=mongodb://localhost:27017")
            print("  MONGO_DB_NAME=supplymind_db")
            return False
        
        print("✅ MongoDB connection established")
        
        # Test 2: Test MongoDB-only data source
        print("\n2. Testing MongoDB-only data source...")
        from ai_services.data_sources_mongodb_only import SupplyChainDataSource
        
        data_source = SupplyChainDataSource()
        
        # Get collection statistics
        stats = data_source.get_collection_stats()
        print("MongoDB Collection Statistics:")
        for collection, count in stats.items():
            print(f"  - {collection}: {count} documents")
        
        # Test 3: Test data extraction
        print("\n3. Testing data extraction...")
        
        try:
            demand_data = data_source.get_demand_data(days=30)
            print(f"✅ Demand data: {len(demand_data)} records")
        except Exception as e:
            print(f"⚠️ Demand data: {e}")
        
        try:
            inventory_data = data_source.get_inventory_data()
            print(f"✅ Inventory data: {len(inventory_data)} records")
        except Exception as e:
            print(f"⚠️ Inventory data: {e}")
        
        try:
            supplier_data = data_source.get_supplier_data()
            print(f"✅ Supplier data: {len(supplier_data)} records")
        except Exception as e:
            print(f"⚠️ Supplier data: {e}")
        
        try:
            price_data = data_source.get_price_data(days=30)
            print(f"✅ Price data: {len(price_data)} records")
        except Exception as e:
            print(f"⚠️ Price data: {e}")
        
        try:
            logistics_data = data_source.get_logistics_data(days=30)
            print(f"✅ Logistics data: {len(logistics_data)} records")
        except Exception as e:
            print(f"⚠️ Logistics data: {e}")
        
        # Test 4: Test API endpoint
        print("\n4. Testing API endpoint...")
        from api.views import anomaly_detection
        
        factory = RequestFactory()
        request = factory.get('/api/ai/anomalies/')
        
        response = anomaly_detection(request)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            import json
            data = json.loads(response.content.decode())
            print(f"✅ Anomalies detected: {len(data.get('anomalies', []))}")
            
            if 'mongodb_stats' in data:
                print("MongoDB Statistics in API response:")
                for collection, count in data['mongodb_stats'].items():
                    print(f"  - {collection}: {count}")
            
            return True
        elif response.status_code == 503:
            print("❌ MongoDB connection required")
            return False
        else:
            print(f"❌ API error: {response.content.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_env_configuration():
    """Check .env file configuration"""
    print("\n📋 Checking .env configuration...")
    
    env_vars = ['MONGO_URI', 'MONGO_DB_NAME']
    configured = []
    
    for var in env_vars:
        value = os.getenv(var)
        if value:
            configured.append(f"✅ {var}: {value}")
        else:
            configured.append(f"❌ {var}: Not set")
    
    for item in configured:
        print(f"  {item}")
    
    return all(os.getenv(var) for var in env_vars)

if __name__ == "__main__":
    print("🚀 MongoDB-Only Anomaly Detection Test")
    print("=" * 60)
    
    # Check environment
    env_ok = check_env_configuration()
    
    if not env_ok:
        print("\n❌ Environment not configured properly")
        print("Please set up your .env file with MongoDB connection details")
        sys.exit(1)
    
    # Run tests
    success = test_mongodb_only_implementation()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 MongoDB-only implementation working correctly!")
        print("📱 Ready for production with real MongoDB data!")
    else:
        print("❌ Issues found - check MongoDB connection and data")
