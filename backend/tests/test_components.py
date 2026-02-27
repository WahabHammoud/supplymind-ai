import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_services'))

try:
    from data_sources import SupplyChainDataSource
    from anomaly_detection import SupplyChainAnomalyDetector
    from anomaly_utils import AnomalyUtils
    
    print('✅ All imports successful')
    
    # Test data source
    data_source = SupplyChainDataSource()
    demand_data = data_source.get_demand_data(days=30)
    print(f'✅ Got {len(demand_data)} demand records')
    
    # Test anomaly detection
    detector = SupplyChainAnomalyDetector()
    anomalies = detector.detect_demand_anomalies(demand_data)
    print(f'✅ Detected {len(anomalies)} demand anomalies')
    
    # Test utils
    normalized = AnomalyUtils.normalize_anomaly_data(anomalies)
    prioritized = AnomalyUtils.prioritize_anomalies(normalized)
    print(f'✅ Processed anomalies: {len(prioritized)}')
    
    print('🎉 All components working correctly!')
    
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()
