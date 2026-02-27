"""
Debug MongoDB connection in Django context
"""

import os
import sys
import django
from django.conf import settings

# Add backend to path
sys.path.append(os.path.dirname(__file__))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
django.setup()

def debug_mongodb_connection():
    try:
        print("🔍 Debugging MongoDB Connection in Django Context")
        print("=" * 50)
        
        from api.mongo import get_db, mongodb_healthy
        
        # Test connection
        is_healthy = mongodb_healthy()
        print(f"MongoDB healthy: {is_healthy}")
        
        db = get_db()
        print(f"Database object: {db}")
        
        if db is not None:
            # Test inventory collection
            inventory_items = list(db.inventory_items.find({}))
            print(f"Total inventory items: {len(inventory_items)}")
            
            if inventory_items:
                print("\nSample inventory item:")
                item = inventory_items[0]
                print(f"  Keys: {list(item.keys())}")
                print(f"  Sample: {item}")
                
                # Check required fields
                required_fields = ['quantity_on_hand', 'reorder_point']
                print(f"\nRequired fields check:")
                for field in required_fields:
                    value = item.get(field)
                    print(f"  {field}: {value} (type: {type(value)})")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_mongodb_connection()
