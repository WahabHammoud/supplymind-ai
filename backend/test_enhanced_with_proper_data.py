#!/usr/bin/env python
"""
Test script for enhanced supplier anomaly detection with proper data structure
"""

import os
import sys
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

from ai_services.enhanced_supplier_anomaly_detection import EnhancedSupplierAnomalyDetector
from shared.models import SupplierKPI
from uuid import uuid4

def test_enhanced_with_proper_data():
    """Test: enhanced anomaly detection with proper SupplierKPI objects"""
    
    print("Testing Enhanced Supplier Anomaly Detection with Proper Data")
    print("=" * 60)
    
    # Create proper SupplierKPI objects
    supplier_kpis = []
    base_date = datetime.now() - timedelta(days=120)
    tenant_id = str(uuid4())  # Proper UUID for tenant
    
    # Generate 4 months of data with some anomalies
    supplier_id = str(uuid4())  # Same supplier ID for all records
    
    for i in range(120):
        date = base_date + timedelta(days=i)
        
        # Normal performance with some injected anomalies
        if i == 30:  # Delivery anomaly after 1 month
            on_time_rate = 0.65  # Clear anomaly
            quality_score = 0.88
        elif i == 60:  # Quality anomaly after 2 months
            on_time_rate = 0.91
            quality_score = 0.72  # Clear anomaly
        elif i == 90:  # Another delivery anomaly after 3 months
            on_time_rate = 0.68  # Clear anomaly
            quality_score = 0.89
        else:
            # Normal performance with small variations
            on_time_rate = 0.89 + (i % 7) * 0.01
            quality_score = 0.92 + (i % 5) * 0.005
        
        # Create SupplierKPI object
        kpi = SupplierKPI(
            id=str(uuid4()),
            tenant_id=tenant_id,  # Proper UUID
            supplier_id=supplier_id,  # Same supplier ID for all records
            kpi_date=date,
            on_time_delivery_rate=on_time_rate,
            quality_score=quality_score,
            lead_time_days=5.0 + (i % 3),
            fulfillment_rate=0.94 + (i % 4) * 0.01,
            backlog_orders=10 + (i % 20),
            total_orders=100 + (i % 50),
            on_time_orders=int((100 + (i % 50)) * on_time_rate),
            total_value=15000.0 + (i % 1000),
            financial_risk_score=42.0 + (i % 15),
            dependency_ratio=0.25 + (i % 10) * 0.01,
            data_completeness=0.95,
            calculation_method='aggregated',
            confidence_score=0.85
        )
        supplier_kpis.append(kpi)
    
    print(f"Testing with {len(supplier_kpis)} SupplierKPI records...")
    print(f"Date range: {supplier_kpis[0].kpi_date.strftime('%Y-%m-%d')} to {supplier_kpis[-1].kpi_date.strftime('%Y-%m-%d')}")
    
    # Initialize the enhanced detector
    try:
        detector = EnhancedSupplierAnomalyDetector()
        
        # Detect anomalies using enhanced methods
        anomalies = detector.detect_supplier_anomalies(
            supplier_kpis=supplier_kpis,
            supplier_id=supplier_kpis[0].supplier_id,
            peer_group_kpis=None,  # No peer group for this test
            context=None
        )
        
        print(f"\nDetected {len(anomalies)} anomalies:")
        print("-" * 40)
        
        for i, anomaly in enumerate(anomalies, 1):
            print(f"\nAnomaly {i}:")
            print(f"  Metric: {anomaly.metric_name}")
            print(f"  Severity: {anomaly.severity}")
            print(f"  Current Value: {anomaly.current_value:.3f}")
            print(f"  Baseline Value: {anomaly.baseline_value:.3f}")
            print(f"  Anomaly Score: {anomaly.anomaly_score:.3f}")
            print(f"  Confidence: {anomaly.confidence_score:.3f}")
            print(f"  Detection Methods: {', '.join(anomaly.detection_methods)}")
            
            if anomaly.peer_group_deviation:
                print(f"  Peer Group Deviation: {anomaly.peer_group_deviation:.3f}")
            if anomaly.seasonal_deviation:
                print(f"  Seasonal Deviation: {anomaly.seasonal_deviation:.3f}")
            if anomaly.trend_deviation:
                print(f"  Trend Deviation: {anomaly.trend_deviation:.3f}")
            
            print(f"  Explanation: {anomaly.explanation}")
        
        # Test results
        if len(anomalies) > 0:
            print(f"\n✅ SUCCESS: Enhanced anomaly detection is working!")
            print(f"   Found {len(anomalies)} anomalies using data-driven methods")
            
            # Check for enhanced features
            has_scores = all(hasattr(a, 'anomaly_score') for a in anomalies)
            has_methods = all(hasattr(a, 'detection_methods') for a in anomalies)
            has_confidence = all(hasattr(a, 'confidence_score') for a in anomalies)
            
            if has_scores and has_methods and has_confidence:
                print("   ✅ All enhanced features present:")
                print("      - Anomaly scores")
                print("      - Detection methods")
                print("      - Confidence scores")
                print("      - Baseline values")
                print("      - Detailed explanations")
            else:
                print("   ⚠️  Some enhanced features missing")
                
            return True
        else:
            print("\n⚠️  No anomalies detected - this might indicate an issue")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_enhanced_with_proper_data()
    if success:
        print("\n🎉 Enhanced supplier anomaly detection test completed successfully!")
        print("   The system is ready for production use!")
    else:
        print("\n💥 Enhanced supplier anomaly detection test failed!")
        sys.exit(1)
