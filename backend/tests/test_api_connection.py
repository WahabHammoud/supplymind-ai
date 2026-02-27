import requests

try:
    response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
    print(f'Status Code: {response.status_code}')
    
    if response.status_code == 200:
        data = response.json()
        print(f'✅ Backend API working')
        print(f'Total anomalies: {len(data.get("anomalies", []))}')
        
        if 'data_sources' in data:
            print('Data sources:')
            for source, count in data['data_sources'].items():
                print(f'  - {source}: {count} records')
        
        if 'mongodb_stats' in data:
            print('MongoDB stats:')
            for collection, count in data['mongodb_stats'].items():
                print(f'  - {collection}: {count} documents')
        
    else:
        print(f'❌ Backend API error: {response.text}')
        
except Exception as e:
    print(f'❌ Connection failed: {e}')
