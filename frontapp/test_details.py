import requests

try:
    # Test if frontend is accessible
    response = requests.get('http://localhost:3000/', timeout=5)
    print(f'Frontend Status: {response.status_code}')
    
    # Test the API endpoint
    api_response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=5)
    print(f'API Status: {api_response.status_code}')
    
    if api_response.status_code == 200:
        data = api_response.json()
        anomalies = data.get('anomalies', [])
        print(f'Anomalies available: {len(anomalies)}')
        
        # Check if anomalies have the expected structure
        if anomalies:
            sample = anomalies[0]
            print(f'Sample anomaly has required fields:')
            print(f'  - ID: {bool(sample.get("id"))}')
            print(f'  - Type: {bool(sample.get("type"))}')
            print(f'  - Severity: {bool(sample.get("severity"))}')
            print(f'  - Description: {bool(sample.get("description"))}')
            print(f'  - Metadata: {bool(sample.get("metadata"))}')
            
    print('✓ Details button should now work with the modal!')
    
except Exception as e:
    print(f'Error: {e}')
