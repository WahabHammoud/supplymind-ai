import requests
import json

def test_anomaly_endpoint():
    try:
        response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
        print(f'Status Code: {response.status_code}')
        
        if response.status_code == 200:
            data = response.json()
            print('✓ Anomaly detection endpoint working!')
            print(f'Total anomalies: {len(data.get("anomalies", []))}')
            print(f'Detection types: {data.get("detection_types", {})}')
            
            # Show first anomaly as example
            anomalies = data.get('anomalies', [])
            if anomalies:
                print('\nSample anomaly:')
                sample = anomalies[0]
                print(f'  Type: {sample.get("type")}')
                print(f'  Severity: {sample.get("severity")}')
                print(f'  Description: {sample.get("description")}')
                
            # Show summary statistics
            stats = data.get('summary', {}).get('statistics', {})
            if stats:
                print('\nStatistics:')
                print(f'  Critical: {stats.get("critical_count", 0)}')
                print(f'  High: {stats.get("high_count", 0)}')
                print(f'  Medium: {stats.get("medium_count", 0)}')
                print(f'  Low: {stats.get("low_count", 0)}')
                
        else:
            print(f'❌ Error: {response.text}')
            
    except Exception as e:
        print(f'❌ Request failed: {e}')

if __name__ == "__main__":
    test_anomaly_endpoint()
