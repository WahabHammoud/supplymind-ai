"""
CSV to MongoDB Migration Script
Loads dummy data from CSV files into MongoDB collections
"""

import csv
import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any, List

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Environment variables may not be loaded from .env file")

# Add backend path
sys.path.append(os.path.dirname(__file__))

from api.mongo import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSVToMongoMigrator:
    """Migrate CSV data to MongoDB collections"""
    
    def __init__(self):
        self.db = get_db()
        base_dir = os.path.dirname(__file__)
        # Prefer backend/dummy_data. Keep scripts/dummy_data as fallback for compatibility.
        default_data_dir = os.path.normpath(os.path.join(base_dir, '..', 'dummy_data'))
        legacy_data_dir = os.path.join(base_dir, 'dummy_data')
        self.csv_dir = default_data_dir if os.path.exists(default_data_dir) else legacy_data_dir
        self._supplier_name_by_id = self._load_supplier_name_map()
        self._products_by_id, self._products_by_supplier_id = self._load_product_maps()

    def _load_supplier_name_map(self) -> Dict[str, str]:
        """Load supplier id->name from suppliers.csv for order denormalization."""
        mapping: Dict[str, str] = {}
        suppliers_path = os.path.join(self.csv_dir, 'suppliers.csv')
        if not os.path.exists(suppliers_path):
            return mapping
        try:
            with open(suppliers_path, 'r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    supplier_id = row.get('id', '')
                    name = row.get('name', '')
                    if supplier_id:
                        mapping[supplier_id] = name
        except Exception:
            return {}
        return mapping

    def _load_product_maps(self):
        """Load product metadata maps for purchase-order enrichment."""
        by_id: Dict[str, Dict[str, str]] = {}
        by_supplier: Dict[str, Dict[str, str]] = {}
        products_path = os.path.join(self.csv_dir, 'products.csv')
        if not os.path.exists(products_path):
            return by_id, by_supplier
        try:
            with open(products_path, 'r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    product_id = row.get('id', '')
                    supplier_id = row.get('supplier_id', '')
                    if product_id:
                        by_id[product_id] = row
                    if supplier_id and supplier_id not in by_supplier:
                        by_supplier[supplier_id] = row
        except Exception:
            return {}, {}
        return by_id, by_supplier
        
    def migrate_all_data(self):
        """Migrate all CSV files to MongoDB"""
        if self.db is None:
            logger.error("MongoDB not available. Cannot migrate data.")
            return False

        # Dataset now uses only purchase orders; remove stale sales records.
        self.db.sales_orders.delete_many({})

        migrations = [
            ('inventory_items.csv', 'inventory_items', self._process_inventory_items),
            ('suppliers.csv', 'suppliers', self._process_suppliers),
            ('supplier_kpis.csv', 'supplier_kpis', self._process_supplier_kpis),
            ('purchase_orders.csv', 'purchase_orders', self._process_purchase_orders),
            ('risk_events.csv', 'risk_events', self._process_risk_events),
            ('product_categories.csv', 'product_categories', self._process_product_categories),
            ('products.csv', 'products', self._process_products),
            ('product_variants.csv', 'product_variants', self._process_product_variants),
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
                if isinstance(processed_record, list):
                    records.extend([r for r in processed_record if r])
                elif processed_record:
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
        created_at = row.get('created_at', '')
        promised_ship_at = row.get('promised_ship_at', '')
        return {
            'id': row.get('id', ''),
            'order_number': row.get('order_number', ''),
            'customer_id': row.get('customer_id', ''),
            'customer_name': row.get('customer_name', row.get('customer_id', '')),
            'status': row.get('status', ''),
            'currency': row.get('currency', ''),
            'promised_ship_at': row.get('promised_ship_at', ''),
            'order_date': created_at[:10] if created_at else '',
            'delivery_date': promised_ship_at[:10] if promised_ship_at else '',
            'subtotal': float(row.get('subtotal', 0) or 0),
            'tax': float(row.get('tax', 0) or 0),
            'shipping': float(row.get('shipping', 0) or 0),
            'discount': float(row.get('discount', 0) or 0),
            'total': float(row.get('total', 0) or 0),
            'total_amount': float(row.get('total', 0) or 0),
            'notes': row.get('notes', ''),
            'tenant_id': row.get('tenant_id', ''),
            'owner_user_id': row.get('owner_user_id', ''),
            'created_at': created_at,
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
            # Current CSV schema uses contact_email/contact_phone.
            'email': row.get('contact_email', row.get('email', '')),
            'phone': row.get('contact_phone', row.get('phone', '')),
            'address': row.get('address', ''),
            'city': row.get('city', ''),
            'country': row.get('country', ''),
            'postal_code': row.get('postal_code', ''),
            'category': row.get('category', ''),
            'website': row.get('website', ''),
            'tax_id': row.get('tax_id', ''),
            'payment_terms': row.get('payment_terms', ''),
            'lead_time_days': int(row.get('lead_time_days', 0) or 0),
            # Keep compatibility with both quality_rating and rating fields.
            'quality_rating': float(row.get('quality_rating', row.get('rating', 0)) or 0),
            'on_time_delivery_rate': float(row.get('on_time_delivery_rate', 0) or 0),
            'is_active': row.get('active', '').lower() == 'true' if row.get('active') is not None else True,
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_supplier_kpis(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process supplier KPI record (supports legacy and current CSV schemas)."""
        supplier_id = row.get('supplier_id', '')
        if not supplier_id:
            return []

        created_at = row.get('created_at', '')
        updated_at = row.get('updated_at', '')
        period_raw = row.get('period', '') or row.get('kpi_date', '')
        period_end = period_raw[:10] if period_raw else ''
        period_start = f"{period_end[:7]}-01" if len(period_end) >= 7 else ''
        base_id = row.get('id', '')

        def _f(value, default=None):
            if value is None or value == '':
                return default
            try:
                return float(value)
            except Exception:
                return default

        def _i(value, default=None):
            if value is None or value == '':
                return default
            try:
                return int(float(value))
            except Exception:
                return default

        # Read both legacy and current schema fields.
        on_time_rate = _f(row.get('on_time_delivery_rate'))
        defect_rate = _f(row.get('defect_rate'))
        lead_time_days = _f(row.get('lead_time_days', row.get('avg_lead_time')))
        fulfillment_rate = _f(row.get('fulfillment_rate'))
        backlog_orders = _i(row.get('backlog_orders'))
        total_orders = _i(row.get('total_orders', row.get('order_count')))
        on_time_orders = _i(row.get('on_time_orders'))
        total_value = _f(row.get('total_value'))
        quality_score = _f(row.get('quality_score'))
        if quality_score is None and defect_rate is not None:
            quality_score = max(0.0, min(1.0, 1.0 - defect_rate))
        financial_risk_score = _f(row.get('financial_risk_score'))
        dependency_ratio = _f(row.get('dependency_ratio'))

        if on_time_orders is None and on_time_rate is not None and total_orders is not None:
            on_time_orders = int(round(on_time_rate * total_orders))

        metric_rows: List[Dict[str, Any]] = []
        metric_specs = [
            ('on_time_delivery_rate', on_time_rate, 0.95, '%'),
            ('quality_score', quality_score, 0.95, '%'),
            ('lead_time_days', lead_time_days, None, 'days'),
            ('fulfillment_rate', fulfillment_rate, 0.97, '%'),
            ('backlog_orders', backlog_orders, None, 'count'),
            ('financial_risk_score', financial_risk_score, None, 'score'),
            ('dependency_ratio', dependency_ratio, 0.50, 'ratio'),
        ]

        for metric_name, metric_value, target_value, unit in metric_specs:
            if metric_value is None:
                continue
            rec_id = f"{base_id}_{metric_name}" if base_id else f"{supplier_id}_{period_end}_{metric_name}"
            metric_rows.append(
                {
                    'id': rec_id,
                    'supplier_id': supplier_id,
                    'kpi_type': metric_name,
                    'value': float(metric_value),
                    'target_value': target_value,
                    'unit': unit,
                    'period_start': period_start,
                    'period_end': period_end,
                    'period': period_raw,
                    'tenant_id': row.get('tenant_id', ''),
                    'created_at': created_at,
                    'updated_at': updated_at,
                }
            )

        # Keep one aggregate compatibility row for older code paths, but avoid forced zero defaults.
        compatibility_row = {
            'id': f"{base_id}_aggregate" if base_id else f"{supplier_id}_{period_end}_aggregate",
            'supplier_id': supplier_id,
            'period': period_raw,
            'period_start': period_start,
            'period_end': period_end,
            'total_orders': total_orders if total_orders is not None else 0,
            'on_time_orders': on_time_orders if on_time_orders is not None else 0,
            'total_value': total_value if total_value is not None else 0.0,
            'avg_lead_time': lead_time_days if lead_time_days is not None else 0.0,
            'quality_score': quality_score if quality_score is not None else 0.0,
            # Use neutral defaults instead of hard-zero when not provided in source CSV.
            'financial_risk_score': financial_risk_score if financial_risk_score is not None else 50.0,
            'dependency_ratio': dependency_ratio if dependency_ratio is not None else 0.5,
            'order_count': total_orders if total_orders is not None else 0,
            'tenant_id': row.get('tenant_id', ''),
            'created_at': created_at,
            'updated_at': updated_at,
        }
        metric_rows.append(compatibility_row)
        return metric_rows
    
    def _process_purchase_orders(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process purchase order record"""
        supplier_id = row.get('supplier_id', '')
        product_id = row.get('product_id', '')
        product = self._products_by_id.get(product_id)
        if product is None:
            product = self._products_by_supplier_id.get(supplier_id, {})
            product_id = product.get('id', product_id)

        created_at = row.get('created_at', '')
        expected_receipt_at = row.get('expected_receipt_at', '')
        quantity = int(float(row.get('quantity', 0) or 0))
        unit_cost = float(row.get('unit_cost', product.get('cost', 0)) or 0)
        subtotal = float(row.get('subtotal', 0) or 0)
        tax = float(row.get('tax', 0) or 0)
        shipping = float(row.get('shipping', 0) or 0)
        discount = float(row.get('discount', 0) or 0)
        total = float(row.get('total', 0) or 0)

        if subtotal <= 0 and quantity > 0 and unit_cost > 0:
            subtotal = round(quantity * unit_cost, 2)
        if total <= 0:
            total = round(subtotal + tax + shipping - discount, 2)

        product_sku = row.get('product_sku', '') or product.get('sku', '')
        product_name = product.get('name', '')

        return {
            'id': row.get('id', ''),
            'order_number': row.get('order_number', ''),
            'supplier_id': supplier_id,
            'supplier_name': self._supplier_name_by_id.get(supplier_id, ''),
            'product_id': product_id,
            'item_id': product_id,  # compatibility alias used by analytics/anomaly code paths
            'product_sku': product_sku,
            'product_name': product_name,
            'category_id': product.get('category_id', ''),
            'quantity': quantity,
            'unit_cost': unit_cost,
            'unit_price': unit_cost,
            'status': row.get('status', ''),
            'currency': row.get('currency', ''),
            'expected_receipt_at': expected_receipt_at,
            'order_date': created_at[:10] if created_at else '',
            'delivery_date': expected_receipt_at[:10] if expected_receipt_at else '',
            'subtotal': subtotal,
            'tax': tax,
            'shipping': shipping,
            'discount': discount,
            'total': total,
            'total_amount': total,
            'notes': row.get('notes', ''),
            'tenant_id': row.get('tenant_id', ''),
            'owner_user_id': row.get('owner_user_id', ''),
            'created_at': created_at,
            'updated_at': row.get('updated_at', ''),
            'on_time_delivery': row.get('on_time_delivery', '').lower() == 'true',
            'delivery_delay_days': int(row.get('delivery_delay_days', 0) or 0),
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
    
    def _process_product_categories(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process product category record"""
        return {
            'id': row.get('id', ''),
            'name': row.get('name', ''),
            'description': row.get('description', ''),
            'parent_category_id': row.get('parent_category_id', ''),
            'is_active': row.get('is_active', '').lower() == 'true',
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_products(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process product record"""
        return {
            'id': row.get('id', ''),
            'name': row.get('name', ''),
            'description': row.get('description', ''),
            'sku': row.get('sku', ''),
            'category_id': row.get('category_id', ''),
            'supplier_id': row.get('supplier_id', ''),
            'base_price': float(row.get('base_price', 0) or 0),
            'cost': float(row.get('cost', 0) or 0),
            'weight': float(row.get('weight', 0) or 0),
            'dimensions': row.get('dimensions', ''),
            'is_active': row.get('is_active', '').lower() == 'true',
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def _process_product_variants(self, row: Dict[str, str]) -> Dict[str, Any]:
        """Process product variant record"""
        return {
            'id': row.get('id', ''),
            'product_id': row.get('product_id', ''),
            'product_name': row.get('product_name', ''),
            'variant_name': row.get('variant_name', ''),
            'sku': row.get('sku', ''),
            'price': float(row.get('price', 0) or 0),
            'cost': float(row.get('cost', 0) or 0),
            'weight': float(row.get('weight', 0) or 0),
            'is_active': row.get('is_active', '').lower() == 'true',
            'tenant_id': row.get('tenant_id', ''),
            'created_at': row.get('created_at', ''),
            'updated_at': row.get('updated_at', '')
        }
    
    def create_indexes(self):
        """Create necessary indexes for performance"""
        if self.db is None:
            return False
        
        logger.info("Creating database indexes...")
        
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
        self.db.purchase_orders.create_index('product_id')
        self.db.purchase_orders.create_index('product_sku')
        self.db.purchase_orders.create_index('status')
        
        # Risk events indexes
        self.db.risk_events.create_index('severity')
        self.db.risk_events.create_index('category')
        self.db.risk_events.create_index('status')
        self.db.risk_events.create_index('detected_at')
        
        # Product categories indexes
        self.db.product_categories.create_index('name')
        self.db.product_categories.create_index('parent_category_id')
        
        # Products indexes
        self.db.products.create_index('sku')
        self.db.products.create_index('category_id')
        self.db.products.create_index('supplier_id')
        self.db.products.create_index('is_active')
        
        # Product variants indexes
        self.db.product_variants.create_index('product_id')
        self.db.product_variants.create_index('sku')
        self.db.product_variants.create_index('is_active')
        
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
        if self.db is None:
            return False
        
        collections = [
            ('inventory_items', 'inventory items'),
            ('suppliers', 'suppliers'),
            ('supplier_kpis', 'supplier KPIs'),
            ('purchase_orders', 'purchase orders'),
            ('risk_events', 'risk events'),
            ('product_categories', 'product categories'),
            ('products', 'products'),
            ('product_variants', 'product variants')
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
