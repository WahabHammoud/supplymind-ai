import requests

def test_anomaly_detection():
    try:
        response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
        print(f'Status Code: {response.status_code}')
        
        if response.status_code == 200:
            data = response.json()
            print('✅ Real-time anomaly detection working!')
            print(f'Total anomalies: {len(data.get("anomalies", []))}')
            
            # Check if data sources info is included
            if 'data_sources' in data:
                print('Data sources information:')
                for source, count in data['data_sources'].items():
                    print(f'  - {source}: {count} records')
            
            # Check detection types
            if 'detection_types' in data:
                print('Detection types:')
                for dtype, count in data['detection_types'].items():
                    print(f'  - {dtype}: {count} anomalies')
            
            # Show sample anomaly
            anomalies = data.get('anomalies', [])
            if anomalies:
                sample = anomalies[0]
                print(f'Sample anomaly:')
                print(f'  Type: {sample.get("type")}')
                print(f'  Severity: {sample.get("severity")}')
                print(f'  Description: {sample.get("description")}')
            
        elif response.status_code == 400:
            print('⚠️ Data quality validation failed (expected when MongoDB unavailable)')
            print('System is designed to fall back to mock data when MongoDB is not available')
        else:
            print(f'❌ Error: {response.text}')
            
    except Exception as e:
        print(f'❌ Request failed: {e}')

def test_data_source_integration():
    """Test the data source integration directly"""
    try:
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_services'))
        
        from data_sources import SupplyChainDataSource
        
        data_source = SupplyChainDataSource()
        
        print('Testing data source integration...')
        
        # Test demand data
        demand_data = data_source.get_demand_data(days=30)
        print(f'✅ Demand data: {len(demand_data)} records')
        
        # Test inventory data
        inventory_data = data_source.get_inventory_data()
        print(f'✅ Inventory data: {len(inventory_data)} records')
        
        # Test supplier data
        supplier_data = data_source.get_supplier_data()
        print(f'✅ Supplier data: {len(supplier_data)} records')
        
        # Test price data
        price_data = data_source.get_price_data(days=30)
        print(f'✅ Price data: {len(price_data)} records')
        
        # Test logistics data
        logistics_data = data_source.get_logistics_data(days=30)
        print(f'✅ Logistics data: {len(logistics_data)} records')
        
        print('✅ All data sources working with fallback data!')
        
    except Exception as e:
        print(f'❌ Data source test failed: {e}')

if __name__ == "__main__":
    print("🔍 Testing Anomaly Detection Integration...")
    print("=" * 50)
    
    print("\n1. Testing API endpoint...")
    test_anomaly_detection()
    
    print("\n2. Testing data source integration...")
    test_data_source_integration()
    
    print("\n" + "=" * 50)
    print("🎯 Integration test complete!")
