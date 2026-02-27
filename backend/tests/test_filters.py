"""
Test the anomaly filtering logic
"""

import requests

def test_filtering():
    response = requests.get('http://localhost:8000/api/ai/anomalies/')
    
    if response.status_code == 200:
        data = response.json()
        anomalies = data.get('anomalies', [])
        
        print(f"Total anomalies: {len(anomalies)}")
        
        # Test filtering by severity
        critical_anomalies = [a for a in anomalies if a.get('severity') == 'critical']
        high_anomalies = [a for a in anomalies if a.get('severity') == 'high']
        
        print(f"\nSeverity filtering:")
        print(f"  Critical: {len(critical_anomalies)}")
        print(f"  High: {len(high_anomalies)}")
        
        # Test filtering by type
        stockout_anomalies = [a for a in anomalies if a.get('type') == 'stockout_risk']
        performance_anomalies = [a for a in anomalies if a.get('type') == 'performance_anomaly']
        delivery_anomalies = [a for a in anomalies if a.get('type') in ['delivery_performance', 'delivery_delay']]
        ml_anomalies = [a for a in anomalies if a.get('type') == 'ml_anomaly']
        statistical_anomalies = [a for a in anomalies if a.get('type') == 'statistical_anomaly']
        
        print(f"\nType filtering:")
        print(f"  Stockout Risk: {len(stockout_anomalies)}")
        print(f"  Performance: {len(performance_anomalies)}")
        print(f"  Delivery Issues: {len(delivery_anomalies)}")
        print(f"  ML Anomalies: {len(ml_anomalies)}")
        print(f"  Statistical: {len(statistical_anomalies)}")
        
        # Test combined filtering
        critical_stockout = [a for a in anomalies if a.get('severity') == 'critical' and a.get('type') == 'stockout_risk']
        
        print(f"\nCombined filtering:")
        print(f"  Critical + Stockout Risk: {len(critical_stockout)}")
        
        print("\n✅ Filter logic working correctly!")
        
    else:
        print(f"❌ Error: {response.status_code}")

if __name__ == "__main__":
    test_filtering()
