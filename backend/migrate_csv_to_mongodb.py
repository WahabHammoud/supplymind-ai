"""
CSV to MongoDB Migration Script
Loads dummy data from CSV files into MongoDB collections
"""

import csv
import os
import sys
import logging
from datetime import datetime
from typing import List, Dict, Any

# Add backend path
sys.path.append(os.path.dirname(__file__))

from api.mongo import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSVToMongoMigrator:
    """Migrate CSV data to MongoDB collections"""
    
    def __init__(self):
        self.db = get_db()
        self.csv_dir = os.path.join(os.path.dirname(__file__), 'dummy_data')
        
    def migrate_all_data(self):
        """Migrate all CSV files to MongoDB"""
        if not self.db:
            logger.error("MongoDB not available. Cannot migrate data.")
            return False
        
        migrations = [
            ('sales_orders.csv', 'sales_orders', self._process_sales_orders),
            ('inventory_items.csv', 'inventory_items', self._process_inventory_items),
            ('suppliers.csv', 'suppliers', self._process_suppliers),
            ('supplier_kpis.csv', 'supplier_kpis', self._process_supplier_kpis),
            ('purchase_orders.csv', 'purchase_orders', self._process_purchase_orders),
            ('risk_events.csv', 'risk_events', self._process_risk_events),
        ]
        
        success_count = 0
        
        for csv_file, collection_name, processor in migrations:
            try:
                if self._migrate_csv_file(csv_file, collection_name, processor):
                    success_count += 1
                    logger.info(f"✅ Successfully migrated {csv_file} to {collection_name}")
                else:
                    logger.warning(f"⚠️ Skipped {csv_file}")
            except Exception as e:
                logger.error(f"❌ Failed to migrate {csv_file}: {e}")
        
        logger.info(f"Migration complete: {success_count}/{len(migrations)} files migrated")
        return success_count == len(migrations)
    
    def _migrate_csv_file(self, csv_file: str, collection_name: str, processor):
        """Migrate a single CSV file"""
        csv_path = os.path.join(self.csv_dir, csv_file)
        
        if not os.path.exists(csv_path):
            logger.warning(f"CSV file not found: {csv_path}")
            return False
        
        # Clear existing data
        self.db[collection_name].delete_many({})
        
        # Read and process CSV
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            records = []
            
            for row in reader:
                processed_record = processor(row)
                if processed_record:
                    records.append(processed_record)
            
            # Insert records in batches
            if records:
                self.db[collection_name].insert_many(records)
                logger.info(f"Inserted {len(records)} records into {collection_name}")
                return True
            else:
                logger.warning(f"No valid records found in {csv_file}")
                return False
    
    def _process_sales_orders(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process sales order record"""
        return {
            'id': row.get('id', ''),
            'order_number': row.get('order_number', ''),
            'customer_id': row.get('customer_id', ''),
            'status': row.get('status', ''),
            'currency': row.get('currency', ''),
            'promised_ship_at': row.get('promised_ship_at', ''),
            'subtotal': float(row.get('subtotal', 0) or 0),
            'tax': float(row.get('tax', 0) or 0),
            'shipping': float(row.get('shipping', 0) or 0),
            'discount': float(row.get('discount', 0) or 0),
            'total': float(row.get('total', 0) or 0),
            'notes': row.get('notes', ''),
            'tenant_id': row.get('tenant_id', ''),
            'owner_user_id': row.get('owner_user_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_inventory_items(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process inventory item record"""
        return {
            'id': row.get('id', ''),
            'sku': row.get('sku', ''),
            'name': row.get('name', ''),
            'description': row.get('description', ''),
            'category': row.get('category', ''),
            'subcategory': row.get('subcategory', ''),
            'supplier_id': row.get('supplier_id', ''),
            'unit_of_measure': row.get('unit_of_measure', ''),
            'unit_cost': float(row.get('unit_cost', 0) or 0),
            'unit_price': float(row.get('unit_price', 0) or 0),
            'quantity_on_hand': int(row.get('quantity_on_hand', 0) or 0),
            'reorder_point': int(row.get('reorder_point', 0) or 0),
            'reorder_quantity': int(row.get('reorder_quantity', 0) or 0),
            'location': row.get('location', ''),
            'lot_number': row.get('lot_number', ''),
            'expiration_date': row.get('expiration_date', ''),
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_suppliers(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process supplier record"""
        return {
            'id': row.get('id', ''),
            'name': row.get('name', ''),
            'email': row.get('email', ''),
            'phone': row.get('phone', ''),
            'address': row.get('address', ''),
            'city': row.get('city', ''),
            'country': row.get('country', ''),
            'postal_code': row.get('postal_code', ''),
            'category': row.get('category', ''),
            'website': row.get('website', ''),
            'tax_id': row.get('tax_id', ''),
            'payment_terms': row.get('payment_terms', ''),
            'lead_time_days': int(row.get('lead_time_days', 0) or 0),
            'quality_rating': float(row.get('quality_rating', 0) or 0),
            'on_time_delivery_rate': float(row.get('on_time_delivery_rate', 0) or 0),
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_supplier_kpis(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process supplier KPI record"""
        return {
            'supplier_id': row.get('supplier_id', ''),
            'period': row.get('period', ''),
            'total_orders': int(row.get('total_orders', 0) or 0),
            'on_time_orders': int(row.get('on_time_orders', 0) or 0),
            'total_value': float(row.get('total_value', 0) or 0),
            'avg_lead_time': float(row.get('avg_lead_time', 0) or 0),
            'quality_score': float(row.get('quality_score', 0) or 0),
            'financial_risk_score': float(row.get('financial_risk_score', 0) or 0),
            'dependency_ratio': float(row.get('dependency_ratio', 0) or 0),
            'order_count': int(row.get('order_count', 0) or 0),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_purchase_orders(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process purchase order record"""
        return {
            'id': row.get('id', ''),
            'order_number': row.get('order_number', ''),
            'supplier_id': row.get('supplier_id', ''),
            'status': row.get('status', ''),
            'currency': row.get('currency', ''),
            'item_id': row.get('item_id', ''),
            'quantity': int(row.get('quantity', 0) or 0),
            'unit_price': float(row.get('unit_price', 0) or 0),
            'total': float(row.get('total', 0) or 0),
            'promised_date': row.get('promised_date', ''),
            'notes': row.get('notes', ''),
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', ''),
            'on_time_delivery': row.get('on_time_delivery', '').lower() == 'true',
            'delivery_delay_days': int(row.get('delivery_delay_days', 0) or 0)
        }
    
    def _process_risk_events(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process risk event record"""
        return {
            'id': row.get('id', ''),
            'event_type': row.get('event_type', ''),
            'severity': row.get('severity', ''),
            'category': row.get('category', ''),
            'description': row.get('description', ''),
            'probability': float(row.get('probability', 0) or 0),
            'impact': float(row.get('impact', 0) or 0),
            'risk_score': float(row.get('risk_score', 0) or 0),
            'status': row.get('status', ''),
            'supplier_id': row.get('supplier_id', ''),
            'item_id': row.get('item_id', ''),
            'location': row.get('location', ''),
            'detected_at': row.get('detected_at', ''),
            'resolved_at': row.get('resolved_at', ''),
            'mitigation_plan': row.get('mitigation_plan', ''),
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def create_indexes(self):
        """Create necessary indexes for performance"""
        if not self.db:
            return False
        
        logger.info("Creating database indexes...")
        
        # Sales orders indexes
        self.db.sales_orders.create_index('created_at')
        self.db.sales_orders.create_index('status')
        self.db.sales_orders.create_index('customer_id')
        
        # Inventory items indexes
        self.db.inventory_items.create_index('sku')
        self.db.inventory_items.create_index('supplier_id')
        self.db.inventory_items.create_index('quantity_on_hand')
        self.db.inventory_items.create_index('category')
        
        # Suppliers indexes
        self.db.suppliers.create_index('country')
        self.db.suppliers.create_index('category')
        
        # Supplier KPIs indexes
        self.db.supplier_kpis.create_index('supplier_id')
        self.db.supplier_kpis.create_index('period')
        
        # Purchase orders indexes
        self.db.purchase_orders.create_index('created_at')
        self.db.purchase_orders.create_index('supplier_id')
        self.db.purchase_orders.create_index('status')
        self.db.purchase_orders.create_index('item_id')
        
        # Risk events indexes
        self.db.risk_events.create_index('severity')
        self.db.risk_events.create_index('category')
        self.db.risk_events.create_index('status')
        self.db.risk_events.create_index('detected_at')
        
        # Anomaly detection indexes
        self.db.anomaly_detections.create_index('created_at')
        self.db.active_anomalies.create_index('detected_at')
        self.db.active_anomalies.create_index('severity')
        self.db.alerts.create_index('timestamp')
        self.db.alerts.create_index('severity')
        
        logger.info("✅ Database indexes created successfully")
        return True
    
    def verify_migration(self):
        """Verify that data was migrated correctly"""
        if not self.db:
            return False
        
        collections = [
            ('sales_orders', 'sales orders'),
            ('inventory_items', 'inventory items'),
            ('suppliers', 'suppliers'),
            ('supplier_kpis', 'supplier KPIs'),
            ('purchase_orders', 'purchase orders'),
            ('risk_events', 'risk events')
        ]
        
        logger.info("Verifying migration results:")
        
        for collection_name, description in collections:
            count = self.db[collection_name].count_documents({})
            logger.info(f"  📊 {description.capitalize()}: {count} records")
        
        return True

def main():
    """Main migration function"""
    logger.info("🚀 Starting CSV to MongoDB migration...")
    
    migrator = CSVToMongoMigrator()
    
    # Run migration
    success = migrator.migrate_all_data()
    
    if success:
        # Create indexes
        migrator.create_indexes()
        
        # Verify migration
        migrator.verify_migration()
        
        logger.info("✅ Migration completed successfully!")
    else:
        logger.error("❌ Migration failed!")
    
    return success

if __name__ == "__main__":
    main()
