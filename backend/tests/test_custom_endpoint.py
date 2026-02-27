import requests
import json

def test_custom_anomaly_endpoint():
    try:
        # Test data for custom anomaly detection
        test_data = {
            "demand_data": [
                {"date": "2026-02-20", "demand": 100},
                {"date": "2026-02-21", "demand": 150},
                {"date": "2026-02-22", "demand": 500},  # Anomaly spike
                {"date": "2026-02-23", "demand": 120},
                {"date": "2026-02-24", "demand": 110}
            ],
            "inventory_data": [
                {
                    "id": "item1",
                    "name": "Test Product",
                    "quantity_on_hand": 5,
                    "reorder_point": 20,
                    "days_since_last_sale": 200,
                    "unit_price": 50
                }
            ],
            "filters": {
                "min_severity": "medium"
            }
        }
        
        response = requests.post(
            'http://localhost:8000/api/ai/anomalies/detect/',
            json=test_data,
            timeout=10
        )
        
        print(f'Status Code: {response.status_code}')
        
        if response.status_code == 200:
            data = response.json()
            print('✓ Custom anomaly detection endpoint working!')
            print(f'Total detected: {data.get("total_detected", 0)}')
            print(f'Filtered count: {data.get("filtered_count", 0)}')
            
            # Show detected anomalies
            anomalies = data.get('anomalies', [])
            if anomalies:
                print('\nDetected anomalies:')
                for i, anomaly in enumerate(anomalies[:3]):
                    print(f'  {i+1}. {anomaly.get("type")} - {anomaly.get("severity")} - {anomaly.get("description")}')
                    
        else:
            print(f'❌ Error: {response.text}')
            
    except Exception as e:
        print(f'❌ Request failed: {e}')

def test_statistics_endpoint():
    try:
        response = requests.get('http://localhost:8000/api/ai/anomalies/statistics/', timeout=10)
        print(f'\nStatistics Endpoint Status Code: {response.status_code}')
        
        if response.status_code == 200:
            data = response.json()
            print('✓ Statistics endpoint working!')
            print(f'Recent detections: {len(data.get("recent_detections", []))}')
            
            trend_data = data.get('trend_data', {})
            print(f'Total detections: {trend_data.get("total_detections", 0)}')
            print(f'Total anomalies: {trend_data.get("total_anomalies", 0)}')
            
        else:
            print(f'❌ Statistics Error: {response.text}')
            
    except Exception as e:
        print(f'❌ Statistics Request failed: {e}')

if __name__ == "__main__":
    test_custom_anomaly_endpoint()
    test_statistics_endpoint()
