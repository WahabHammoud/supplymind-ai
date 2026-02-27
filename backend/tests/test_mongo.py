import sys
import os
sys.path.append(os.path.dirname(__file__))

try:
    from api.mongo import get_db, mongodb_healthy
    print('MongoDB health check:', mongodb_healthy())
    db = get_db()
    if db:
        print('MongoDB connection successful')
        print('Collections:', db.list_collection_names())
    else:
        print('MongoDB connection failed')
except Exception as e:
    print(f'Error: {e}')
