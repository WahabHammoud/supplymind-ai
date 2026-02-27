import requests

try:
    response = requests.get('http://localhost:8000/api/ai/anomalies/', timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        anomalies = data.get('anomalies', [])
        
        print(f"Total anomalies: {len(anomalies)}")
        
        if anomalies:
            print("\n🎯 Anomaly Details:")
            for i, anomaly in enumerate(anomalies):
                print(f"\n{i+1}. Anomaly:")
                print(f"   ID: {anomaly.get('id')}")
                print(f"   Type: {anomaly.get('type')}")
                print(f"   Severity: {anomaly.get('severity')}")
                print(f"   Confidence: {anomaly.get('confidence')}")
                print(f"   Date: {anomaly.get('date')}")
                print(f"   Description: {anomaly.get('description')}")
                print(f"   Method: {anomaly.get('method')}")
                print(f"   Value: {anomaly.get('value')}")
                print(f"   Threshold: {anomaly.get('threshold')}")
                print(f"   Metadata: {anomaly.get('metadata')}")
        
        print(f"\n📊 Detection Types:")
        detection_types = data.get('detection_types', {})
        for dtype, count in detection_types.items():
            print(f"   - {dtype}: {count}")
            
    else:
        print(f"❌ Error: {response.text}")
        
except Exception as e:
    print(f"❌ Connection failed: {e}")
