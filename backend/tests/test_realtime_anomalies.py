import requests

try:
    response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
    print(f'Status Code: {response.status_code}')
    
    if response.status_code == 200:
        data = response.json()
        print('✅ Anomaly detection working with real-time data source!')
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
        
    else:
        print(f'❌ Error: {response.text}')
        
except Exception as e:
    print(f'❌ Request failed: {e}')
