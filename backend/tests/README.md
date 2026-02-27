# Backend Tests

This folder contains test files for the SupplyMind AI backend anomaly detection system.

## Test Files

### Data Creation Tests
- **`create_anomaly_test_data.py`** - Creates comprehensive test data in MongoDB that generates 5+ anomalies in each category (demand, inventory, supplier, price, logistics)

### API Tests
- **`test_api_connection.py`** - Tests basic API connection and returns anomaly statistics
- **`test_anomaly_details.py`** - Tests API and displays detailed anomaly information
- **`test_filters.py`** - Tests anomaly filtering logic and verifies filter counts

### Debug Tests
- **`debug_inventory.py`** - Debugs inventory data extraction from MongoDB
- **`debug_mongodb_django.py`** - Tests MongoDB connection in Django context

### Integration Tests
- **`test_components.py`** - Tests individual anomaly detection components
- **`test_full_pipeline.py`** - Tests complete anomaly detection pipeline
- **`test_django_imports.py`** - Tests Django imports and basic functionality
- **`test_mongodb_only.py`** - Tests MongoDB-only implementation
- **`test_view_function.py`** - Tests anomaly detection view function directly

### Django Management Commands
- **`test_anomaly_integration.py`** - Django management command for testing anomaly detection integration

## Usage

### Run all tests:
```bash
cd tests
python test_api_connection.py
python test_anomaly_details.py
python test_filters.py
```

### Create test data:
```bash
python create_anomaly_test_data.py
```

### Debug specific issues:
```bash
python debug_mongodb_django.py
python debug_inventory.py
```

## Test Data Structure

The test data creates:
- **Demand anomalies**: 5 spikes in sales orders
- **Inventory anomalies**: 5 stockouts + 5 overstocks + 5 obsolescence risks
- **Supplier anomalies**: 5 poor performance suppliers
- **Price anomalies**: 5 price spikes in purchase orders
- **Logistics anomalies**: 5 delivery delay days
- **Risk events**: 25 risk events (5 per type)

## Expected Results

When tests pass, you should see:
- **Total anomalies**: 20+ across all categories
- **MongoDB connection**: ✅ Connected
- **API response**: ✅ Status 200 with valid data
- **Filters**: ✅ Working correctly with proper counts
