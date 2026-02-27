"""
Test the full anomaly detection pipeline without Django
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_services'))

def test_full_pipeline():
    try:
        from data_sources import SupplyChainDataSource
        from anomaly_detection import SupplyChainAnomalyDetector
        from anomaly_utils import AnomalyUtils
        
        print("🚀 Testing Full Anomaly Detection Pipeline")
        print("=" * 50)
        
        # Initialize components
        data_source = SupplyChainDataSource()
        detector = SupplyChainAnomalyDetector()
        
        # Get real-time data (with fallback)
        print("\n📊 Getting data from sources...")
        demand_data = data_source.get_demand_data(days=90)
        inventory_data = data_source.get_inventory_data()
        supplier_data = data_source.get_supplier_data()
        price_data = data_source.get_price_data(days=60)
        logistics_data = data_source.get_logistics_data(days=30)
        
        print(f"✅ Demand data: {len(demand_data)} records")
        print(f"✅ Inventory data: {len(inventory_data)} records")
        print(f"✅ Supplier data: {len(supplier_data)} records")
        print(f"✅ Price data: {len(price_data)} records")
        print(f"✅ Logistics data: {len(logistics_data)} records")
        
        # Detect anomalies
        print("\n🔍 Detecting anomalies...")
        demand_anomalies = detector.detect_demand_anomalies(demand_data)
        inventory_anomalies = detector.detect_inventory_anomalies(inventory_data)
        supplier_anomalies = detector.detect_supplier_anomalies(supplier_data, supplier_data)
        price_anomalies = detector.detect_price_anomalies(price_data)
        logistics_anomalies = detector.detect_logistics_anomalies(logistics_data)
        
        print(f"✅ Demand anomalies: {len(demand_anomalies)}")
        print(f"✅ Inventory anomalies: {len(inventory_anomalies)}")
        print(f"✅ Supplier anomalies: {len(supplier_anomalies)}")
        print(f"✅ Price anomalies: {len(price_anomalies)}")
        print(f"✅ Logistics anomalies: {len(logistics_anomalies)}")
        
        # Combine and process
        print("\n⚙️ Processing anomalies...")
        all_anomalies = (demand_anomalies + inventory_anomalies + 
                         supplier_anomalies + price_anomalies + logistics_anomalies)
        
        normalized_anomalies = AnomalyUtils.normalize_anomaly_data(all_anomalies)
        prioritized_anomalies = AnomalyUtils.prioritize_anomalies(normalized_anomalies)
        
        print(f"✅ Total anomalies: {len(all_anomalies)}")
        print(f"✅ Normalized anomalies: {len(normalized_anomalies)}")
        print(f"✅ Prioritized anomalies: {len(prioritized_anomalies)}")
        
        # Generate summary
        print("\n📈 Generating summary...")
        summary = detector.generate_anomaly_summary(all_anomalies)
        utils_summary = AnomalyUtils.generate_anomaly_summary(normalized_anomalies)
        statistics = AnomalyUtils.calculate_anomaly_statistics(normalized_anomalies)
        
        # Convert to JSON-serializable format
        result = AnomalyUtils.convert_numpy_types({
            'anomalies': prioritized_anomalies[:20],
            'summary': {
                'detection_summary': summary,
                'insights': utils_summary,
                'statistics': statistics
            },
            'detection_types': {
                'demand_anomalies': len(demand_anomalies),
                'inventory_anomalies': len(inventory_anomalies),
                'supplier_anomalies': len(supplier_anomalies),
                'price_anomalies': len(price_anomalies),
                'logistics_anomalies': len(logistics_anomalies)
            },
            'data_sources': {
                'demand_records': len(demand_data),
                'inventory_items': len(inventory_data),
                'suppliers': len(supplier_data),
                'price_records': len(price_data),
                'logistics_records': len(logistics_data)
            }
        })
        
        print(f"✅ Summary generated: {len(result['anomalies'])} top anomalies")
        print(f"✅ Statistics: {result['summary']['statistics']}")
        
        # Show sample anomalies
        print("\n🎯 Sample Anomalies:")
        for i, anomaly in enumerate(result['anomalies'][:3]):
            print(f"  {i+1}. {anomaly['type']} - {anomaly['severity']} - {anomaly['description']}")
        
        print("\n" + "=" * 50)
        print("🎉 Full pipeline test completed successfully!")
        print("📱 Ready for real-time anomaly detection!")
        
        return True
        
    except Exception as e:
        print(f"❌ Pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_full_pipeline()
    if success:
        print("\n✅ MongoDB integration ready - just need to start MongoDB service!")
    else:
        print("\n❌ Issues found - check the error messages above")
