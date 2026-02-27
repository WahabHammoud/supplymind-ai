"""
Test Django imports for anomaly detection
"""

import os
import sys
import django
from django.conf import settings

# Add backend to path
sys.path.append(os.path.dirname(__file__))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

def test_django_imports():
    try:
        print("🔍 Testing Django imports...")
        
        # Test imports
        from ai_services.data_sources import SupplyChainDataSource
        from ai_services.anomaly_detection import SupplyChainAnomalyDetector
        from ai_services.anomaly_utils import AnomalyUtils
        
        print("✅ All imports successful")
        
        # Test basic functionality
        data_source = SupplyChainDataSource()
        demand_data = data_source.get_demand_data(days=30)
        print(f"✅ Got {len(demand_data)} demand records")
        
        detector = SupplyChainAnomalyDetector()
        anomalies = detector.detect_demand_anomalies(demand_data)
        print(f"✅ Detected {len(anomalies)} anomalies")
        
        print("🎉 Django integration working!")
        return True
        
    except Exception as e:
        print(f"❌ Django import test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_django_imports()
