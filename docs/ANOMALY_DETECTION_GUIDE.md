# Anomaly Detection System Documentation

## Overview

The SupplyMind AI Anomaly Detection System provides real-time monitoring and intelligent analysis of supply chain data to identify unusual patterns, potential risks, and operational issues. The system uses multiple advanced algorithms to detect anomalies across demand, inventory, supplier performance, pricing, and logistics domains.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Detection Methods](#detection-methods)
3. [API Reference](#api-reference)
4. [Frontend Components](#frontend-components)
5. [Configuration](#configuration)
6. [Troubleshooting](#troubleshooting)
7. [Examples](#examples)

---

## Architecture Overview

### System Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API     │    │   Detection     │
│   (React)        │◄──►│   (Django)        │◄──►│   Engine         │
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • REST Endpoints │    │ • Statistical   │
│ • Cards         │    │ • Data Processing│    │ • ML Models     │
│ • Filters       │    │ • MongoDB        │    │ • Time Series   │
│ • Export        │    │ • Serialization │    │ • Ensemble      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Data Flow

1. **Data Collection**: Real-time data from various sources
2. **Feature Engineering**: Create predictive features
3. **Multi-Algorithm Detection**: Apply multiple detection methods
4. **Ensemble Voting**: Combine results with confidence scoring
5. **Prioritization**: Rank anomalies by severity and importance
6. **Storage**: Store results in MongoDB with timestamps
7. **API Delivery**: Serve processed data to frontend
8. **Visualization**: Display anomalies in interactive dashboard

---

## Detection Methods

### Statistical Methods

#### Z-Score Detection
- **Purpose**: Identify values that deviate significantly from the mean
- **Threshold**: Default 2.5 standard deviations
- **Use Case**: Detecting sudden demand spikes or drops

```python
z_scores = abs((values - mean_val) / std_val)
anomaly_indices = np.where(z_scores > threshold)[0]
```

#### IQR (Interquartile Range)
- **Purpose**: Identify outliers using quartile-based boundaries
- **Threshold**: 1.5 × IQR from Q1 and Q3
- **Use Case**: Detecting unusual inventory levels

```python
Q1 = np.percentile(values, 25)
Q3 = np.percentile(values, 75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
```

#### Moving Average Deviation
- **Purpose**: Detect deviations from rolling averages
- **Windows**: 7-day and 30-day moving averages
- **Use Case**: Identifying trend breaks and pattern changes

### Machine Learning Methods

#### Isolation Forest
- **Purpose**: Random forest-based outlier detection
- **Contamination**: 0.1 (expected outlier proportion)
- **Use Case**: General anomaly detection across all domains

```python
from sklearn.ensemble import IsolationForest
model = IsolationForest(contamination=0.1, random_state=42)
predictions = model.fit_predict(features_scaled)
```

#### One-Class SVM
- **Purpose**: Learn normal data boundary and flag outliers
- **Kernel**: RBF (Radial Basis Function)
- **Use Case**: Detecting complex multi-dimensional anomalies

#### Local Outlier Factor (LOF)
- **Purpose**: Density-based outlier detection
- **Neighbors**: 20 nearest neighbors
- **Use Case**: Identifying local anomalies in dense regions

### Time Series Methods

#### Seasonal Decomposition
- **Purpose**: Separate trend, seasonal, and residual components
- **Method**: Classical decomposition
- **Use Case**: Detecting seasonal anomalies in demand data

#### Change Point Detection
- **Purpose**: Identify sudden shifts in data patterns
- **Window Size**: 14 days before and after
- **Use Case**: Detecting supply chain disruptions

#### Pattern Analysis
- **Purpose**: Detect breaks in recurring patterns
- **Pattern Length**: Configurable (default: 7 days)
- **Use Case**: Identifying deviations from weekly/daily cycles

---

## API Reference

### Base URL
```
http://localhost:8000/api/ai/anomalies/
```

### Endpoints

#### GET /api/ai/anomalies/
**Description**: Get comprehensive anomaly detection results

**Response**:
```json
{
  "anomalies": [
    {
      "id": "anomaly_1",
      "type": "stockout_risk",
      "severity": "high",
      "confidence": 0.85,
      "date": "2026-02-26",
      "description": "Stock level critically low for Product A",
      "value": null,
      "threshold": null,
      "method": "inventory_analysis",
      "metadata": {
        "item_id": "item_123",
        "current_stock": 5,
        "reorder_point": 20
      },
      "priority_rank": 1,
      "priority_score": 42.5
    }
  ],
  "summary": {
    "detection_summary": {
      "total_anomalies": 20,
      "by_severity": {"critical": 0, "high": 18, "medium": 25, "low": 0}
    },
    "insights": {
      "summary": "Detected 20 anomalies across all domains",
      "key_insights": ["Most common issue: stockout risk (8 occurrences)"],
      "recommendations": ["Increase safety stock levels for critical items"]
    },
    "statistics": {
      "total_count": 20,
      "average_confidence": 0.73,
      "critical_count": 0,
      "high_count": 18
    }
  },
  "detection_types": {
    "demand_anomalies": 15,
    "inventory_anomalies": 14,
    "supplier_anomalies": 9,
    "price_anomalies": 5
  }
}
```

#### POST /api/ai/anomalies/detect/
**Description**: Detect anomalies in custom provided data

**Request Body**:
```json
{
  "demand_data": [
    {"date": "2026-02-20", "demand": 100},
    {"date": "2026-02-21", "demand": 150},
    {"date": "2026-02-22", "demand": 500}
  ],
  "inventory_data": [
    {
      "id": "item1",
      "name": "Test Product",
      "quantity_on_hand": 5,
      "reorder_point": 20,
      "days_since_last_sale": 200
    }
  ],
  "filters": {
    "min_severity": "medium",
    "start_date": "2026-02-01",
    "end_date": "2026-02-28"
  }
}
```

**Response**:
```json
{
  "anomalies": [...],
  "summary": {...},
  "statistics": {...},
  "total_detected": 3,
  "filtered_count": 3
}
```

#### GET /api/ai/anomalies/statistics/
**Description**: Get anomaly detection statistics and trends

**Response**:
```json
{
  "recent_detections": [...],
  "trend_data": {
    "daily_counts": [
      {"_id": "2026-02-26", "total_anomalies": 15, "detection_count": 1}
    ],
    "total_detections": 30,
    "total_anomalies": 450
  },
  "summary_stats": {
    "avg_anomalies_per_day": 15.0,
    "max_anomalies_per_day": 25,
    "min_anomalies_per_day": 5,
    "total_days_with_detections": 30
  }
}
```

---

## Frontend Components

### AnomalyDashboard Component

**Location**: `frontapp/src/pages/AnomalyDashboard.tsx`

**Props**: None (uses internal state management)

**Features**:
- Real-time anomaly monitoring
- Summary cards with key metrics
- Detection type distribution
- Tabbed interface (Anomalies, Insights, Recommendations)
- Filtering by severity and type
- Export functionality

**State Management**:
```typescript
const [anomalyData, setAnomalyData] = useState<AnomalyData | null>(null);
const [loading, setLoading] = useState(true);
const [selectedSeverity, setSelectedSeverity] = useState('all');
const [selectedType, setSelectedType] = useState('all');
const [activeTab, setActiveTab] = useState('anomalies');
```

### AnomalyCard Component

**Location**: `frontapp/src/components/AnomalyCard.tsx`

**Props**:
```typescript
interface AnomalyCardProps {
  anomaly: Anomaly;
  onViewDetails?: (anomaly: Anomaly) => void;
  onResolve?: (anomalyId: string) => void;
}
```

**Features**:
- Severity color coding and icons
- Confidence percentage display
- Metadata visualization
- Action buttons (Details, Resolve)
- Null-safe value formatting

### AnomalyService

**Location**: `frontapp/src/services/anomalyService.ts`

**Methods**:
- `getAnomalyDetection()`: Fetch comprehensive anomaly data
- `detectCustomAnomalies()`: Detect anomalies in custom data
- `getAnomalyStatistics()`: Get statistics and trends
- `exportAnomaliesToCSV()`: Export to CSV format
- `exportAnomaliesToJSON()`: Export to JSON format
- `filterAnomalies()`: Filter anomalies by criteria
- `sortAnomaliesByPriority()`: Sort by priority score

---

## Configuration

### Backend Configuration

#### Detection Thresholds
```python
# In anomaly_detection.py
DEFAULT_THRESHOLDS = {
    'z_score': 2.5,              # Statistical detection
    'iqr_multiplier': 1.5,        # IQR detection
    'isolation_forest_contamination': 0.1,  # ML detection
    'confidence_threshold': 0.7,    # Minimum confidence
}
```

#### MongoDB Collections
```python
# Collections created by the system
db.anomaly_detections      # Main detection results
db.custom_anomaly_detections # Custom data detection results
```

### Frontend Configuration

#### Environment Variables
```bash
# .env file
REACT_APP_API_URL=http://localhost:8000
```

#### Component Configuration
```typescript
// Default filter settings
const defaultFilters = {
  min_severity: 'medium',
  max_age_days: 365,
  min_confidence: 0.5
};
```

---

## Troubleshooting

### Common Issues

#### 1. "Failed to fetch anomaly data"
**Cause**: Backend server not running or API endpoint error
**Solution**: 
- Check if Django server is running on port 8000
- Verify API endpoint is accessible
- Check browser console for specific error messages

#### 2. "Cannot read properties of null (reading 'toFixed')"
**Cause**: Null values in numerical fields
**Solution**: 
- Frontend now handles null values gracefully
- Null values display as "N/A"
- All numerical fields have null checks

#### 3. MongoDB Connection Issues
**Cause**: MongoDB not running or connection string incorrect
**Solution**:
- Verify MongoDB is running
- Check `.env` file for correct MongoDB URI
- Ensure database permissions are correct

#### 4. High Memory Usage
**Cause**: Large datasets in memory during detection
**Solution**:
- Process data in batches
- Use data sampling for large datasets
- Implement pagination for frontend display

### Debug Mode

#### Backend Debugging
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test anomaly detection manually
python manage.py shell
>>> from ai_services.anomaly_detection import SupplyChainAnomalyDetector
>>> detector = SupplyChainAnomalyDetector()
>>> anomalies = detector.detect_demand_anomalies(test_data)
```

#### Frontend Debugging
```javascript
// Enable console logging
console.log('Anomaly data:', anomalyData);

// Check API response
fetch('/api/ai/anomalies/')
  .then(response => response.json())
  .then(data => console.log('API Response:', data));
```

---

## Examples

### Example 1: Detecting Demand Anomalies

```python
from ai_services.anomaly_detection import SupplyChainAnomalyDetector

# Initialize detector
detector = SupplyChainAnomalyDetector()

# Sample demand data
demand_data = [
    {'date': '2026-02-20', 'demand': 100},
    {'date': '2026-02-21', 'demand': 120},
    {'date': '2026-02-22', 'demand': 500},  # Anomaly spike
    {'date': '2026-02-23', 'demand': 110},
]

# Detect anomalies
anomalies = detector.detect_demand_anomalies(demand_data)
print(f"Found {len(anomalies)} demand anomalies")
```

### Example 2: Custom API Request

```javascript
// Detect anomalies in custom data
const customData = {
  demand_data: [
    {date: "2026-02-20", demand: 100},
    {date: "2026-02-21", demand: 500}  // Spike
  ],
  filters: {
    min_severity: "high"
  }
};

fetch('/api/ai/anomalies/detect/', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify(customData)
})
.then(response => response.json())
.then(data => console.log('Custom anomalies:', data));
```

### Example 3: Frontend Integration

```typescript
// Using the anomaly service
import { anomalyService } from '../services/anomalyService';

// Fetch anomaly data
const loadData = async () => {
  try {
    const data = await anomalyService.getAnomalyDetection();
    setAnomalyData(data);
    
    // Get statistics
    const stats = await anomalyService.getAnomalyStatistics();
    console.log('Statistics:', stats);
    
    // Export anomalies
    await anomalyService.exportAnomaliesToCSV(data.anomalies);
  } catch (error) {
    console.error('Error loading anomalies:', error);
  }
};
```

### Example 4: Filtering and Sorting

```typescript
// Filter anomalies by criteria
const filteredAnomalies = anomalyService.filterAnomalies(anomalies, {
  severity: ['high', 'critical'],
  type: ['stockout_risk', 'demand_anomaly'],
  minConfidence: 0.8,
  dateRange: {
    start: '2026-02-01',
    end: '2026-02-28'
  }
});

// Sort by priority
const prioritized = anomalyService.sortAnomaliesByPriority(filteredAnomalies);
```

---

## Performance Considerations

### Backend Optimization

1. **Batch Processing**: Process large datasets in chunks
2. **Caching**: Cache frequently accessed data
3. **Async Processing**: Run detection in background tasks
4. **Database Indexing**: Optimize MongoDB queries

### Frontend Optimization

1. **Virtual Scrolling**: Handle large anomaly lists
2. **Lazy Loading**: Load data on demand
3. **Debouncing**: Prevent excessive API calls
4. **Memoization**: Cache computed values

### Monitoring

1. **Response Time**: Target <2 seconds for API calls
2. **Memory Usage**: Monitor backend memory consumption
3. **Error Rates**: Track failed detection runs
4. **User Engagement**: Monitor dashboard usage patterns

---

## Security Considerations

### API Security

1. **Authentication**: Implement user authentication
2. **Authorization**: Role-based access control
3. **Rate Limiting**: Prevent API abuse
4. **Input Validation**: Sanitize all input data

### Data Privacy

1. **Encryption**: Encrypt sensitive data at rest
2. **Access Logs**: Log all data access
3. **Data Retention**: Define data retention policies
4. **Compliance**: Ensure GDPR/CCPA compliance

---

## Future Enhancements

### Planned Features

1. **Real-time WebSocket**: Live anomaly updates
2. **Machine Learning Training**: Retrain models with new data
3. **Advanced Analytics**: Predictive anomaly forecasting
4. **Mobile App**: Native mobile applications
5. **Integration Hub**: Third-party system integrations

### Scalability Improvements

1. **Microservices**: Split into specialized services
2. **Load Balancing**: Distribute processing load
3. **Cloud Deployment**: Scale with cloud infrastructure
4. **Edge Computing**: Process data closer to source

---

## Support

### Getting Help

1. **Documentation**: Refer to this guide
2. **Code Examples**: Check the examples section
3. **Community**: Join our Discord/Slack channels
4. **Issues**: Report bugs on GitHub

### Contact

- **Technical Support**: support@supplymind-ai.com
- **Documentation**: docs@supplymind-ai.com
- **Sales**: sales@supplymind-ai.com

---

*Last Updated: February 26, 2026*
*Version: 1.0.0*
*Author: SupplyMind AI Team*
