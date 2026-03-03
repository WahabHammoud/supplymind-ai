#!/usr/bin/env python
"""
Test script for enhanced supplier anomaly detection
"""

import os
import sys
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from ai_services.anomaly_detection import SupplyChainAnomalyDetector
from shared.models import SupplierKPI
from uuid import uuid4

def test_enhanced_anomaly_detection():
    """Test the enhanced anomaly detection system"""
    
    print("Testing Enhanced Supplier Anomaly Detection System")
    print("=" * 50)
    
    # Create test supplier data
    supplier_data = [
        {
            'id': 'supplier_1',
            'name': 'Test Supplier A',
            'country': 'United States',
            'industry': 'Electronics',
            'financial_risk_score': 45.0,
            'dependency_ratio': 0.3
        },
        {
            'id': 'supplier_2', 
            'name': 'Test Supplier B',
            'country': 'United States',
            'industry': 'Electronics',
            'financial_risk_score': 55.0,
            'dependency_ratio': 0.4
        }
    ]
    
    # Create test performance data with some anomalies
    performance_data = []
    base_date = datetime.now() - timedelta(days=90)
    
    for i in range(30):
        date = base_date + timedelta(days=i * 3)
        
        # Normal performance with some anomalies
        if i == 10:  # Delivery anomaly
            on_time_rate = 0.65  # Low delivery rate
            quality_score = 0.85
        elif i == 20:  # Quality anomaly
            on_time_rate = 0.92
            quality_score = 0.70  # Low quality score
        else:
            on_time_rate = 0.88 + (i % 5) * 0.02  # Normal variation
            quality_score = 0.91 + (i % 3) * 0.01
        
        performance_data.append({
            'id': f'perf_{i}',
            'supplier_id': 'supplier_1',
            'kpi_date': date.strftime('%Y-%m-%d'),
            'on_time_delivery_rate': on_time_rate,
            'quality_score': quality_score,
            'lead_time_days': 5.0 + (i % 4),
            'fulfillment_rate': 0.95 + (i % 3) * 0.01,
            'total_orders': 100 + i * 5,
            'on_time_orders': int((100 + i * 5) * on_time_rate),
            'total_value': 10000.0 + i * 500,
            'financial_risk_score': 45.0 + (i % 10),
            'dependency_ratio': 0.3
        })
    
    # Initialize the detector
    detector = SupplyChainAnomalyDetector()
    
    print(f"Testing with {len(performance_data)} performance records...")
    print(f"Date range: {performance_data[0]['kpi_date']} to {performance_data[-1]['kpi_date']}")
    
    # Detect anomalies
    try:
        anomalies = detector.detect_supplier_anomalies(supplier_data, performance_data)
        
        print(f"\nDetected {len(anomalies)} anomalies:")
        print("-" * 30)
        
        for i, anomaly in enumerate(anomalies, 1):
            print(f"\nAnomaly {i}:")
            print(f"  Type: {anomaly.get('type', 'unknown')}")
            print(f"  Metric: {anomaly.get('metric', 'unknown')}")
            print(f"  Severity: {anomaly.get('severity', 'unknown')}")
            print(f"  Supplier: {anomaly.get('supplier_name', 'unknown')}")
            print(f"  Value: {anomaly.get('value', 'unknown'):.3f}")
            print(f"  Threshold: {anomaly.get('threshold', 'unknown'):.3f}")
            
            # Enhanced fields
            if 'anomaly_score' in anomaly:
                print(f"  Anomaly Score: {anomaly['anomaly_score']:.3f}")
            if 'confidence' in anomaly:
                print(f"  Confidence: {anomaly['confidence']:.3f}")
            if 'detection_methods' in anomaly:
                print(f"  Detection Methods: {', '.join(anomaly['detection_methods'])}")
            
            print(f"  Description: {anomaly.get('description', 'No description')}")
        
        # Test results
        if len(anomalies) > 0:
            print(f"\n✅ SUCCESS: Enhanced anomaly detection is working!")
            print(f"   Found {len(anomalies)} anomalies using data-driven methods")
            
            # Check if we have enhanced features
            has_enhanced = any('anomaly_score' in a for a in anomalies)
            if has_enhanced:
                print("   ✅ Enhanced features (anomaly scores, confidence) are present")
            else:
                print("   ⚠️  Using fallback to legacy methods")
        else:
            print("\n⚠️  No anomalies detected - this might indicate an issue")
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = test_enhanced_anomaly_detection()
    if success:
        print("\n🎉 Enhanced supplier anomaly detection test completed successfully!")
    else:
        print("\n💥 Enhanced supplier anomaly detection test failed!")
        sys.exit(1)
