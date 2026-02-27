import requests

try:
    # Test the API endpoint that the frontend will call
    response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
    print(f'API Status Code: {response.status_code}')
    
    if response.status_code == 200:
        data = response.json()
        anomalies = data.get('anomalies', [])
        
        # Check if the data structure is compatible with frontend
        print(f'✓ API working! Found {len(anomalies)} anomalies')
        
        # Check first anomaly for null values
        if anomalies:
            sample = anomalies[0]
            print(f'Sample anomaly structure:')
            print(f'  - ID: {sample.get("id")}')
            print(f'  - Type: {sample.get("type")}')
            print(f'  - Severity: {sample.get("severity")}')
            print(f'  - Confidence: {sample.get("confidence")} (type: {type(sample.get("confidence"))})')
            print(f'  - Value: {sample.get("value")} (type: {type(sample.get("value"))})')
            print(f'  - Description: {sample.get("description")}')
            
            # Check if any values are null
            null_fields = [k for k, v in sample.items() if v is None]
            if null_fields:
                print(f'Null fields: {null_fields}')
            else:
                print('✓ No null values found in sample anomaly')
    else:
        print(f'❌ API Error: {response.text}')
        
except Exception as e:
    print(f'❌ Request failed: {e}')
