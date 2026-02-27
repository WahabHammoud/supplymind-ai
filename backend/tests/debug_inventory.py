"""
Debug inventory data extraction from MongoDB
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_services'))

from ai_services.data_sources_mongodb_only import SupplyChainDataSource

def debug_inventory_extraction():
    try:
        data_source = SupplyChainDataSource()
        
        print("🔍 Debugging Inventory Data Extraction")
        print("=" * 50)
        
        # Check MongoDB connection
        print(f"MongoDB connected: {data_source.db is not None}")
        
        # Check inventory collection
        inventory_items = list(data_source.db.inventory_items.find({}))
        print(f"Total inventory items in collection: {len(inventory_items)}")
        
        # Show sample inventory items
        if inventory_items:
            print("\nSample inventory items:")
            for i, item in enumerate(inventory_items[:3]):
                print(f"  {i+1}. {item}")
        
        # Test inventory data extraction
        print("\nTesting inventory data extraction...")
        inventory_data = data_source.get_inventory_data()
        print(f"Extracted inventory data: {len(inventory_data)} records")
        
        if inventory_data:
            print("\nSample extracted data:")
            for i, item in enumerate(inventory_data[:3]):
                print(f"  {i+1}. {item}")
        
        # Test validation
        print("\nTesting data validation...")
        is_valid = data_source.validate_data_quality(inventory_data, 'inventory')
        print(f"Data validation result: {is_valid}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_inventory_extraction()
