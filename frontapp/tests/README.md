# Frontend Tests

This folder contains test files for the SupplyMind AI frontend anomaly dashboard.

## Test Files

### API Tests
- **`test-api.js`** - Simple JavaScript test for API connectivity from frontend context

### HTML Test Pages
- **`test-api.html`** - HTML page to test API response and view full data structure
- **`test-filters.html`** - Interactive test page for anomaly filtering functionality

## Usage

### Test API connectivity:
1. Start the React development server
2. Visit `http://localhost:3000/test-api.html`
3. Check browser console for API response details

### Test filtering:
1. Start the React development server
2. Visit `http://localhost:3000/test-filters.html`
3. Test different filter combinations
4. Verify filter counts match expected results

## Expected Results

When tests pass, you should see:
- **API connection**: ✅ Status 200 with valid data
- **Anomaly count**: 20+ anomalies displayed
- **Filter functionality**: ✅ Working severity and type filters
- **Filter counts**: ✅ "Showing X of Y anomalies" display correct

## Filter Test Data

The test data includes:
- **Critical anomalies**: 16 items
- **High anomalies**: 4 items
- **Stockout Risk**: 4 items
- **Performance**: 7 items
- **Delivery Issues**: 7 items
- **ML Anomalies**: 1 item
- **Statistical**: 1 item

## Integration with Main App

These test pages work alongside the main anomaly dashboard at:
- **Main dashboard**: `http://localhost:3000/anomalies`
- **Debug pages**: `http://localhost:3000/test-*.html`
