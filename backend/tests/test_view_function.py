"""
Test the anomaly detection view function directly
"""

import os
import sys
import django
from django.test import RequestFactory
from django.conf import settings

# Add backend to path
sys.path.append(os.path.dirname(__file__))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

def test_anomaly_view():
    try:
        print("🔍 Testing anomaly detection view function...")
        
        from api.views import anomaly_detection
        
        # Create a mock request
        factory = RequestFactory()
        request = factory.get('/api/ai/anomalies/')
        
        # Call the view function
        response = anomaly_detection(request)
        
        print(f"✅ View function executed successfully!")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            import json
            data = json.loads(response.content.decode())
            print(f"✅ Anomalies returned: {len(data.get('anomalies', []))}")
            
            if 'data_sources' in data:
                print("Data sources:")
                for source, count in data['data_sources'].items():
                    print(f"  - {source}: {count} records")
            
            return True
        else:
            print(f"❌ View returned error: {response.content.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ View test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_anomaly_view()
    if success:
        print("\n🎉 View function working correctly!")
        print("📱 API should work when server is running!")
    else:
        print("\n❌ View function has issues")
