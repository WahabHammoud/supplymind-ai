#!/usr/bin/env python
"""
Simple test to verify enhanced anomaly detection is working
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

def test_simple_enhanced():
    """Simple test with clear anomalies"""
    
    print("Simple Enhanced Anomaly Detection Test")
    print("=" * 40)
    
    # Create test data with clear anomalies
    supplier_kpis = []
    base_date = datetime.now() - timedelta(days=60)
    tenant_id = str(uuid4())
    supplier_id = str(uuid4())
    
    # Normal data
    for i in range(50):
        date = base_date + timedelta(days=i)
        kpi = SupplierKPI(
            id=str(uuid4()),
            tenant_id=tenant_id,
            supplier_id=supplier_id,
            kpi_date=date,
            on_time_delivery_rate=0.88 + (i % 5) * 0.01,
            quality_score=0.91 + (i % 3) * 0.01,
            lead_time_days=5.0,
            fulfillment_rate=0.94,
            data_completeness=0.95,
            calculation_method='aggregated',
            confidence_score=0.85
        )
        supplier_kpis.append(kpi)
    
    # Add clear anomalies
    # Delivery anomaly
    kpi = SupplierKPI(
        id=str(uuid4()),
        tenant_id=tenant_id,
        supplier_id=supplier_id,
        kpi_date=base_date + timedelta(days=51),
        on_time_delivery_rate=0.45,  # Very low - should be detected
        quality_score=0.90,
        lead_time_days=5.0,
        fulfillment_rate=0.94,
        data_completeness=0.95,
        calculation_method='aggregated',
        confidence_score=0.85
    )
    supplier_kpis.append(kpi)
    
    # Quality anomaly
    kpi = SupplierKPI(
        id=str(uuid4()),
        tenant_id=tenant_id,
        supplier_id=supplier_id,
        kpi_date=base_date + timedelta(days=52),
        on_time_delivery_rate=0.88,
        quality_score=0.55,  # Very low - should be detected
        lead_time_days=5.0,
        fulfillment_rate=0.94,
        data_completeness=0.95,
        calculation_method='aggregated',
        confidence_score=0.85
    )
    supplier_kpis.append(kpi)
    
    print(f"Testing with {len(supplier_kpis)} SupplierKPI records...")
    print(f"Including 2 clear anomalies (delivery: 0.45, quality: 0.55)")
    
    # Test enhanced detector
    try:
        detector = EnhancedSupplierAnomalyDetector()
        
        anomalies = detector.detect_supplier_anomalies(
            supplier_kpis=supplier_kpis,
            supplier_id=supplier_id,
            peer_group_kpis=None,
            context=None
        )
        
        print(f"\nDetected {len(anomalies)} anomalies:")
        print("-" * 30)
        
        for i, anomaly in enumerate(anomalies, 1):
            print(f"\nAnomaly {i}:")
            print(f"  Metric: {anomaly.metric_name}")
            print(f"  Severity: {anomaly.severity}")
            print(f"  Current Value: {anomaly.current_value:.3f}")
            print(f"  Baseline Value: {anomaly.baseline_value:.3f}")
            print(f"  Anomaly Score: {anomaly.anomaly_score:.3f}")
            print(f"  Confidence: {anomaly.confidence_score:.3f}")
            print(f"  Detection Methods: {', '.join(anomaly.detection_methods)}")
            print(f"  Explanation: {anomaly.explanation}")
        
        # Check if we detected the clear anomalies
        delivery_anomalies = [a for a in anomalies if a.metric_name == 'on_time_delivery_rate' and a.current_value < 0.5]
        quality_anomalies = [a for a in anomalies if a.metric_name == 'quality_score' and a.current_value < 0.6]
        
        success = len(delivery_anomalies) > 0 and len(quality_anomalies) > 0
        
        if success:
            print(f"\n✅ SUCCESS: Enhanced system detected clear anomalies!")
            print(f"   Found {len(delivery_anomalies)} delivery anomalies")
            print(f"   Found {len(quality_anomalies)} quality anomalies")
            print("   ✅ Enhanced features are working")
        else:
            print(f"\n⚠️  Expected anomalies not detected")
            print(f"   Delivery anomalies found: {len(delivery_anomalies)}")
            print(f"   Quality anomalies found: {len(quality_anomalies)}")
        
        return success
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple_enhanced()
    if success:
        print("\n🎉 Enhanced anomaly detection is working!")
    else:
        print("\n💥 Enhanced anomaly detection test failed!")
        sys.exit(1)
