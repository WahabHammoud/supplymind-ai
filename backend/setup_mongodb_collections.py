"""
MongoDB Collections Setup Script
Creates all necessary collections for AI services
"""
import sys
import os

# Add the parent directory to the path to import Django modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api.settings')
import django
django.setup()

from api.mongo import get_db

def create_collections():
    """Create all necessary MongoDB collections"""
    print("🗄️ Setting up MongoDB Collections...")
    print("=" * 50)
    
    db = get_db()
    if db is None:
        print("❌ MongoDB connection failed. Please check your .env configuration.")
        return False
    
    collections_to_create = [
        'copilot_sessions',
        'copilot_messages',
        'ai_insights',
        'forecast_history',
        'risk_events',
        'anomaly_detections',
        'supplier_analytics',
        'inventory_analytics',
        'demand_forecasts',
        'custom_anomaly_detections'
    ]
    
    existing_collections = db.list_collection_names()
    created_count = 0
    
    for collection_name in collections_to_create:
        if collection_name not in existing_collections:
            db.create_collection(collection_name)
            print(f"✅ Created collection: {collection_name}")
            created_count += 1
        else:
            print(f"ℹ️  Collection already exists: {collection_name}")
    
    # Create indexes for better performance
    print("\n📊 Creating indexes...")
    
    # Copilot indexes
    db.copilot_sessions.create_index([('session_id', 1)], unique=True)
    db.copilot_sessions.create_index([('created_at', -1)])
    db.copilot_messages.create_index([('session_id', 1)])
    db.copilot_messages.create_index([('timestamp', -1)])
    
    # AI services indexes
    db.anomaly_detections.create_index([('created_at', -1)])
    db.forecast_history.create_index([('created_at', -1)])
    db.risk_events.create_index([('created_at', -1)])
    db.ai_insights.create_index([('created_at', -1)])
    
    print("✅ Indexes created successfully")
    
    print("\n" + "=" * 50)
    print(f"🎉 Setup Complete!")
    print(f"📊 Collections created: {created_count}")
    print(f"📁 Total collections: {len(db.list_collection_names())}")
    
    return True

if __name__ == "__main__":
    create_collections()
