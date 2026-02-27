# Testing Guide

This document provides an overview of the testing structure for the SupplyMind AI anomaly detection system.

## Test Organization

### Backend Tests (`backend/tests/`)
All backend test files are organized in `backend/tests/` with comprehensive documentation in `backend/tests/README.md`.

#### Key Test Categories:
- **Data Creation**: `create_anomaly_test_data.py` - Generates test data for anomaly detection
- **API Tests**: `test_api_connection.py`, `test_anomaly_details.py` - Test API endpoints
- **Integration Tests**: `test_full_pipeline.py`, `test_mongodb_only.py` - End-to-end testing
- **Debug Tests**: `debug_*.py` - Troubleshooting specific components

### Frontend Tests (`frontapp/tests/`)
Frontend test files are organized in `frontapp/tests/` with documentation in `frontapp/tests/README.md`.

#### Key Test Files:
- **API Tests**: `test-api.js` - JavaScript API connectivity tests
- **HTML Tests**: `test-*.html` - Interactive test pages for filtering and API responses

## Quick Start

### 1. Create Test Data
```bash
cd backend/tests
python create_anomaly_test_data.py
```

### 2. Test Backend API
```bash
cd backend/tests
python test_api_connection.py
python test_anomaly_details.py
```

### 3. Test Frontend
1. Start React development server: `cd frontapp && npm start`
2. Visit test pages:
   - `http://localhost:3000/test-api.html` - API connectivity
   - `http://localhost:3000/test-filters.html` - Filter functionality

### 4. Test Main Application
- **Backend**: `http://localhost:8000/api/ai/anomalies/`
- **Frontend**: `http://localhost:3000/anomalies`

## Test Data Overview

The test system creates comprehensive data across all supply chain domains:

### Anomaly Categories
- **Demand**: Statistical spikes, ML-detected anomalies
- **Inventory**: Stockout risks, overstocks, obsolescence
- **Supplier**: Performance issues, financial risks, dependency risks
- **Price**: Price spikes and volatility
- **Logistics**: Delivery delays and performance issues

### Expected Results
- **Total Anomalies**: 20+ detected anomalies
- **MongoDB Collections**: 6 collections with test data
- **API Response**: Status 200 with comprehensive anomaly data
- **Frontend Display**: Interactive dashboard with working filters

## Troubleshooting

### Common Issues
1. **MongoDB Connection**: Check `.env` file for `MONGO_URI` and `MONGO_DB_NAME`
2. **Django Server**: Ensure `python manage.py runserver` is running on port 8000
3. **React Server**: Ensure `npm start` is running on port 3000
4. **CORS Issues**: Verify CORS settings in Django allow `http://localhost:3000`

### Debug Commands
```bash
# Test MongoDB connection
cd backend/tests && python debug_mongodb_django.py

# Test API directly
cd backend/tests && python test_api_connection.py

# Test frontend API calls
# Visit http://localhost:3000/test-api.html
```

## Test Coverage

### Backend Components Tested
- ✅ MongoDB data extraction
- ✅ Anomaly detection algorithms
- ✅ API endpoint responses
- ✅ Data validation
- ✅ Error handling

### Frontend Components Tested
- ✅ API integration
- ✅ Filter functionality
- ✅ Data display
- ✅ User interactions

### Integration Tested
- ✅ End-to-end data flow
- ✅ MongoDB → Backend → Frontend
- ✅ Real-time anomaly detection
- ✅ Filter state management

## Maintenance

### Adding New Tests
1. Create test file in appropriate `tests/` folder
2. Update corresponding `README.md`
3. Follow naming convention: `test_*.py` or `test-*.js`
4. Document purpose and expected results

### Updating Test Data
1. Modify `create_anomaly_test_data.py`
2. Update expected results in documentation
3. Re-run tests to verify changes

This testing structure ensures comprehensive coverage and easy maintenance of the SupplyMind AI anomaly detection system.
