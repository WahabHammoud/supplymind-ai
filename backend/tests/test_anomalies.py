#!/usr/bin/env python
"""
Test script for anomaly detection functionality
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_services'))

from anomaly_detection import SupplyChainAnomalyDetector, generate_mock_demand_data, generate_mock_price_data

def test_anomaly_detection():
    print("Testing Anomaly Detection System...")
    
    # Initialize detector
    detector = SupplyChainAnomalyDetector()
    print("✓ Anomaly detector initialized")
    
    # Generate test data
    demand_data = generate_mock_demand_data(days=90)
    price_data = generate_mock_price_data(days=60)
    print(f"✓ Generated {len(demand_data)} demand records and {len(price_data)} price records")
    
    # Test demand anomaly detection
    demand_anomalies = detector.detect_demand_anomalies(demand_data)
    print(f"✓ Detected {len(demand_anomalies)} demand anomalies")
    
    # Test price anomaly detection
    price_anomalies = detector.detect_price_anomalies(price_data)
    print(f"✓ Detected {len(price_anomalies)} price anomalies")
    
    # Test inventory anomaly detection
    inventory_data = [
        {
            'id': f'item_{i}',
            'name': f'Product {i}',
            'quantity_on_hand': 100 - i * 15,
            'reorder_point': 20,
            'days_since_last_sale': i * 20,
            'unit_price': 50 + i * 10
        }
        for i in range(15)
    ]
    inventory_anomalies = detector.detect_inventory_anomalies(inventory_data)
    print(f"✓ Detected {len(inventory_anomalies)} inventory anomalies")
    
    # Test supplier anomaly detection
    supplier_data = [
        {
            'id': f'supplier_{i}',
            'name': f'Supplier {i}',
            'country': ['China', 'United States', 'Germany', 'India', 'Brazil'][i % 5],
            'financial_risk_score': 20 + i * 8,
            'dependency_ratio': 0.1 + i * 0.08,
            'on_time_delivery_rate': 0.95 - i * 0.02,
            'quality_score': 0.98 - i * 0.01
        }
        for i in range(10)
    ]
    supplier_anomalies = detector.detect_supplier_anomalies(supplier_data, supplier_data)
    print(f"✓ Detected {len(supplier_anomalies)} supplier anomalies")
    
    # Generate summary
    all_anomalies = demand_anomalies + inventory_anomalies + supplier_anomalies + price_anomalies
    summary = detector.generate_anomaly_summary(all_anomalies)
    print(f"✓ Generated summary: {summary['total_anomalies']} total anomalies")
    
    # Show sample anomalies
    if all_anomalies:
        print("\nSample anomalies:")
        for i, anomaly in enumerate(all_anomalies[:3]):
            print(f"  {i+1}. {anomaly.get('type', 'unknown')} - {anomaly.get('severity', 'unknown')} - {anomaly.get('description', 'No description')}")
    
    print("\n✅ All tests passed successfully!")
    return True

if __name__ == "__main__":
    try:
        test_anomaly_detection()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)
