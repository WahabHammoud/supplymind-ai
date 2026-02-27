"""
Django management command to test anomaly detection integration
"""

from django.core.management.base import BaseCommand
from ai_services.data_sources import SupplyChainDataSource
from ai_services.anomaly_detection import SupplyChainAnomalyDetector
from ai_services.anomaly_utils import AnomalyUtils
import json

class Command(BaseCommand):
    help = 'Test anomaly detection integration'
    
    def handle(self, *args, **options):
        self.stdout.write("🚀 Testing Anomaly Detection Integration")
        self.stdout.write("=" * 50)
        
        try:
            # Initialize components
            data_source = SupplyChainDataSource()
            detector = SupplyChainAnomalyDetector()
            
            # Get data
            self.stdout.write("\n📊 Getting data from sources...")
            demand_data = data_source.get_demand_data(days=90)
            inventory_data = data_source.get_inventory_data()
            supplier_data = data_source.get_supplier_data()
            price_data = data_source.get_price_data(days=60)
            logistics_data = data_source.get_logistics_data(days=30)
            
            self.stdout.write(f"✅ Demand data: {len(demand_data)} records")
            self.stdout.write(f"✅ Inventory data: {len(inventory_data)} records")
            self.stdout.write(f"✅ Supplier data: {len(supplier_data)} records")
            self.stdout.write(f"✅ Price data: {len(price_data)} records")
            self.stdout.write(f"✅ Logistics data: {len(logistics_data)} records")
            
            # Detect anomalies
            self.stdout.write("\n🔍 Detecting anomalies...")
            demand_anomalies = detector.detect_demand_anomalies(demand_data)
            inventory_anomalies = detector.detect_inventory_anomalies(inventory_data)
            supplier_anomalies = detector.detect_supplier_anomalies(supplier_data, supplier_data)
            price_anomalies = detector.detect_price_anomalies(price_data)
            logistics_anomalies = detector.detect_logistics_anomalies(logistics_data)
            
            self.stdout.write(f"✅ Demand anomalies: {len(demand_anomalies)}")
            self.stdout.write(f"✅ Inventory anomalies: {len(inventory_anomalies)}")
            self.stdout.write(f"✅ Supplier anomalies: {len(supplier_anomalies)}")
            self.stdout.write(f"✅ Price anomalies: {len(price_anomalies)}")
            self.stdout.write(f"✅ Logistics anomalies: {len(logistics_anomalies)}")
            
            # Process results
            all_anomalies = (demand_anomalies + inventory_anomalies + 
                           supplier_anomalies + price_anomalies + logistics_anomalies)
            
            normalized_anomalies = AnomalyUtils.normalize_anomaly_data(all_anomalies)
            prioritized_anomalies = AnomalyUtils.prioritize_anomalies(normalized_anomalies)
            
            # Create result
            result = AnomalyUtils.convert_numpy_types({
                'anomalies': prioritized_anomalies[:20],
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
            
            self.stdout.write(f"\n✅ Total anomalies detected: {len(all_anomalies)}")
            self.stdout.write(f"✅ Top anomalies returned: {len(result['anomalies'])}")
            
            # Show sample
            if result['anomalies']:
                sample = result['anomalies'][0]
                self.stdout.write(f"\n🎯 Sample anomaly:")
                self.stdout.write(f"   Type: {sample['type']}")
                self.stdout.write(f"   Severity: {sample['severity']}")
                self.stdout.write(f"   Description: {sample['description']}")
            
            self.stdout.write("\n" + "=" * 50)
            self.stdout.write("🎉 Django integration test successful!")
            self.stdout.write("📱 API endpoint should work correctly now!")
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Integration test failed: {e}"))
            import traceback
            traceback.print_exc()
