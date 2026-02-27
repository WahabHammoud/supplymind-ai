# SupplyChain Anomaly Detection Guide

## Overview

The SupplyMind AI Anomaly Detection System provides real-time monitoring and intelligent analysis of supply chain data to identify unusual patterns, potential risks, and operational issues. This guide focuses on the data workflow and the specific types of anomalies detected across all supply chain domains.

## Table of Contents

1. [Data Workflow](#data-workflow)
2. [Anomaly Types & Detection Methods](#anomaly-types--detection-methods)
3. [Detection Algorithms](#detection-algorithms)
4. [Data Sources & Processing](#data-sources--processing)
5. [API Integration](#api-integration)
6. [Examples](#examples)

---

## Data Workflow

### End-to-End Data Flow

```
🗄️ MongoDB Collections
    ├── sales_orders → Demand Analysis
    ├── inventory_items → Stock Monitoring  
    ├── suppliers → Performance Tracking
    ├── supplier_kpis → Risk Metrics
    ├── purchase_orders → Price Analysis
    └── risk_events → Disruption Tracking
        ⬇️
🔍 MongoDB Aggregation Pipelines
    ├── Daily/Weekly/Monthly aggregations
    ├── Statistical calculations (mean, std, percentiles)
    ├── Time-based grouping and filtering
    └── Data quality validation
        ⬇️
🧠 Anomaly Detection Engine
    ├── Statistical Methods (Z-score, IQR, Moving Average)
    ├── Machine Learning (Isolation Forest, One-Class SVM)
    ├── Time Series (Seasonal, Change Point, Pattern)
    └── Ensemble Voting with Confidence Scoring
        ⬇️
📊 Processing & Prioritization
    ├── Anomaly normalization and standardization
    ├── Priority scoring and ranking
    ├── Severity classification (Critical/High/Medium/Low)
    └── Metadata enrichment
        ⬇️
🌐 API Response
    ├── Structured JSON response
    ├── Comprehensive statistics
    ├── Actionable insights
    └── Real-time delivery to frontend
```

### Data Processing Pipeline

1. **Data Extraction**: Real-time MongoDB aggregation pipelines extract and transform raw data
2. **Feature Engineering**: Create predictive features from historical patterns
3. **Multi-Algorithm Detection**: Apply multiple detection methods simultaneously
4. **Ensemble Voting**: Combine results with confidence scoring
5. **Prioritization**: Rank anomalies by severity, business impact, and confidence
6. **Storage**: Store results in MongoDB with timestamps and metadata
7. **API Delivery**: Serve processed data via REST API to frontend dashboard

---

## Anomaly Types & Detection Methods

### 1. Demand Anomalies

#### Types Detected
- **Demand Spikes**: Sudden increases in order volume
- **Demand Drops**: Unexpected decreases in demand
- **Pattern Breaks**: Deviations from seasonal/weekly patterns
- **Trend Changes**: Shifts in underlying demand trends

#### Detection Methods
```python
# Statistical Detection
z_score_threshold = 2.5
anomalies = detect_z_score_anomalies(demand_data, threshold)

# Machine Learning Detection
isolation_forest = IsolationForest(contamination=0.1)
ml_anomalies = isolation_forest.fit_predict(features)

# Time Series Detection
seasonal_decomp = seasonal_decompose(demand_series)
residual_anomalies = detect_residual_outliers(seasonal_decomp.resid)
```

#### Data Source
- **Collection**: `sales_orders`
- **Time Window**: 90 days default
- **Aggregation**: Daily demand totals
- **Features**: Order count, total value, average order size

#### Example Output
```json
{
  "type": "ml_anomaly",
  "severity": "high", 
  "confidence": 0.85,
  "description": "Isolation Forest detected anomaly in demand: 228501",
  "value": 228501,
  "method": "isolation_forest",
  "metadata": {"z_score": 5.25, "threshold": 2.0}
}
```

---

### 2. Inventory Anomalies

#### Types Detected
- **Stockout Risk**: Items with critically low stock levels
- **Overstock**: Excessive inventory tying up capital
- **Obsolescence Risk**: Old inventory not moving
- **Reorder Point Issues**: Inappropriate reorder thresholds

#### Detection Methods
```python
# Stockout Risk Detection
if current_stock <= reorder_point:
    severity = "critical" if current_stock == 0 else "high"
    create_stockout_anomaly(item_id, current_stock, reorder_point)

# Overstock Detection  
if current_stock > reorder_point * 5:
    create_overstock_anomaly(item_id, current_stock, optimal_level)

# Obsolescence Detection
if days_since_last_sale > 180:
    severity = "high" if days_since_last_sale > 365 else "medium"
    create_obsolescence_anomaly(item_id, days_since_last_sale)
```

#### Data Source
- **Collection**: `inventory_items`
- **Real-time**: Current stock levels
- **Features**: Quantity, reorder point, days since last sale
- **Integration**: Sales order history for movement analysis

#### Example Output
```json
{
  "type": "stockout_risk",
  "severity": "critical",
  "confidence": 0.9,
  "description": "Stock level critically low for Critical Product 2",
  "metadata": {
    "item_id": "STOCK-2",
    "current_stock": 2,
    "reorder_point": 20
  }
}
```

---

### 3. Supplier Anomalies

#### Types Detected
- **Performance Issues**: Poor delivery or quality metrics
- **Financial Risk**: High financial risk scores
- **Dependency Risk**: Over-reliance on single suppliers
- **Geographic Risk**: Concentration in specific regions

#### Detection Methods
```python
# Performance Anomaly Detection
if on_time_delivery_rate < 0.8:
    create_performance_anomaly(supplier_id, metric, value, threshold)

if quality_score < 0.9:
    create_quality_anomaly(supplier_id, quality_score, threshold)

# Financial Risk Detection
if financial_risk_score > 0.8:
    create_financial_risk_anomaly(supplier_id, risk_score)

# Dependency Risk Detection
if dependency_ratio > 0.8:
    create_dependency_anomaly(supplier_id, dependency_ratio)
```

#### Data Source
- **Collections**: `suppliers`, `supplier_kpis`
- **Metrics**: Delivery performance, quality scores, financial risk
- **Features**: On-time delivery, quality ratings, dependency ratios
- **Integration**: Order history and performance tracking

#### Example Output
```json
{
  "type": "performance_anomaly",
  "severity": "critical",
  "confidence": 0.85,
  "description": "Low delivery_performance: 0.46 (threshold: 0.80)",
  "value": 0.46,
  "threshold": 0.8,
  "metadata": {"supplier_id": "supplier_poor_0"}
}
```

---

### 4. Price Anomalies

#### Types Detected
- **Price Spikes**: Sudden increases in unit prices
- **Price Volatility**: Unusual price fluctuations
- **Supplier Price Inconsistencies**: Price variations across suppliers
- **Market Price Deviations**: Deviations from market benchmarks

#### Detection Methods
```python
# Price Spike Detection
z_scores = abs((prices - rolling_mean) / rolling_std)
spike_anomalies = z_scores > threshold

# Volatility Detection
volatility = prices.rolling(window=30).std()
if volatility > volatility_threshold:
    create_volatility_anomaly(item_id, volatility)

# Statistical Outlier Detection
q1, q3 = np.percentile(prices, [25, 75])
iqr = q3 - q1
outliers = prices[(prices < q1 - 1.5*iqr) | (prices > q3 + 1.5*iqr)]
```

#### Data Source
- **Collection**: `purchase_orders`
- **Time Window**: 60 days default
- **Aggregation**: Daily average prices by item
- **Features**: Unit prices, quantities, supplier information

#### Example Output
```json
{
  "type": "statistical_anomaly",
  "severity": "high",
  "confidence": 0.75,
  "description": "Z-score anomaly detected in price: 150.00 (z-score: 3.2)",
  "value": 150.00,
  "threshold": 2.0,
  "method": "z_score"
}
```

---

### 5. Logistics Anomalies

#### Types Detected
- **Delivery Delays**: Shipments arriving late
- **Performance Issues**: Low on-time delivery rates
- **Route Deviations**: Unusual shipping routes
- **Volume Anomalies**: Unusual shipment volumes

#### Detection Methods
```python
# Delivery Performance Detection
on_time_rate = on_time_shipments / total_shipments
if on_time_rate < 0.8:
    severity = "critical" if on_time_rate < 0.5 else "high"
    create_delivery_performance_anomaly(date, on_time_rate)

# Delay Detection
avg_delay = sum(delays) / len(delays)
if avg_delay > 3:  # More than 3 days average delay
    severity = "critical" if avg_delay > 10 else "high"
    create_delay_anomaly(date, avg_delay)

# Volume Anomaly Detection
z_score = abs(total_shipments - mean_volume) / std_volume
if z_score > 2.5:
    create_volume_anomaly(date, total_shipments, z_score)
```

#### Data Source
- **Collection**: `purchase_orders`
- **Time Window**: 30 days default
- **Aggregation**: Daily shipment metrics
- **Features**: On-time delivery rates, average delays, shipment volumes

#### Example Output
```json
{
  "type": "delivery_performance",
  "severity": "critical",
  "confidence": 0.9,
  "description": "Low on-time delivery rate: 0.00 (threshold: 0.80)",
  "metadata": {
    "date": "2026-02-26",
    "on_time_rate": 0.0,
    "total_shipments": 15
  }
}
```

---

## Detection Algorithms

### Statistical Methods

#### Z-Score Detection
- **Purpose**: Identify values deviating from mean by threshold
- **Formula**: `z = (x - μ) / σ`
- **Threshold**: 2.5 standard deviations
- **Use Cases**: Demand spikes, price anomalies, volume changes

#### IQR (Interquartile Range)
- **Purpose**: Quartile-based outlier detection
- **Formula**: `Outliers = values < Q1 - 1.5×IQR or > Q3 + 1.5×IQR`
- **Use Cases**: Inventory levels, price ranges, delivery times

#### Moving Average Deviation
- **Purpose**: Detect deviations from rolling averages
- **Windows**: 7-day, 30-day moving averages
- **Use Cases**: Trend analysis, pattern breaks

### Machine Learning Methods

#### Isolation Forest
- **Purpose**: Random forest-based outlier detection
- **Contamination**: 0.1 (10% expected outliers)
- **Advantages**: Handles high-dimensional data, no distribution assumptions
- **Use Cases**: Complex multi-dimensional anomalies

#### One-Class SVM
- **Purpose**: Learn normal data boundary
- **Kernel**: RBF (Radial Basis Function)
- **Advantages**: Captures non-linear patterns
- **Use Cases**: Supplier performance, quality metrics

### Time Series Methods

#### Seasonal Decomposition
- **Purpose**: Separate trend, seasonal, residual components
- **Method**: Classical decomposition (additive/multiplicative)
- **Use Cases**: Demand seasonality, periodic patterns

#### Change Point Detection
- **Purpose**: Identify sudden pattern shifts
- **Window Analysis**: Compare before/after windows
- **Use Cases**: Supply chain disruptions, trend changes

---

## Data Sources & Processing

### MongoDB Collections

#### Sales Orders (`sales_orders`)
```javascript
// Sample document
{
  "id": "so_123",
  "customer_id": "customer_456", 
  "status": "confirmed",
  "total": 1500.00,
  "created_at": "2026-02-26T10:30:00Z",
  "updated_at": "2026-02-26T10:30:00Z"
}
```

#### Inventory Items (`inventory_items`)
```javascript
// Sample document
{
  "product_id": "prod_789",
  "product_name": "Copper Wire",
  "product_sku": "CW-001",
  "warehouse_id": "wh_main",
  "quantity": 150,
  "reorder_point": 50,
  "created_at": "2026-02-26T10:30:00Z"
}
```

#### Suppliers (`suppliers`)
```javascript
// Sample document
{
  "id": "supplier_101",
  "name": "Global Components Inc",
  "country": "China",
  "category": "Manufacturing",
  "created_at": "2026-02-26T10:30:00Z"
}
```

### Aggregation Pipelines

#### Demand Aggregation
```javascript
[
  {
    $match: {
      created_at: {$gte: ISODate("2025-12-28")},
      status: {$in: ["confirmed", "shipped", "delivered"]}
    }
  },
  {
    $group: {
      _id: {$dateToString: {format: "%Y-%m-%d", date: "$created_at"}},
      demand: {$sum: "$total"},
      order_count: {$sum: 1},
      avg_order_value: {$avg: "$total"}
    }
  },
  {$sort: {_id: 1}}
]
```

#### Inventory Aggregation
```javascript
[
  {
    $match: {
      quantity: {$exists: true},
      reorder_point: {$exists: true}
    }
  },
  {
    $project: {
      product_id: 1,
      product_name: 1,
      quantity: 1,
      reorder_point: 1,
      stock_ratio: {$divide: ["$quantity", "$reorder_point"]}
    }
  }
]
```

---

## API Integration

### Main Endpoint
```
GET /api/ai/anomalies/
```

### Response Structure
```json
{
  "anomalies": [
    {
      "id": "anomaly_1",
      "type": "stockout_risk",
      "severity": "critical",
      "confidence": 0.85,
      "date": "2026-02-26",
      "description": "Stock level critically low",
      "value": 5,
      "threshold": 20,
      "method": "inventory_analysis",
      "metadata": {"item_id": "STOCK-001"},
      "priority_rank": 1,
      "priority_score": 42.5
    }
  ],
  "summary": {
    "detection_summary": {"total_anomalies": 20},
    "insights": {
      "summary": "Detected 20 anomalies across all domains",
      "key_insights": ["Most common: stockout risk"],
      "recommendations": ["Increase safety stock levels"]
    },
    "statistics": {"average_confidence": 0.73}
  },
  "detection_types": {
    "demand_anomalies": 14,
    "inventory_anomalies": 14,
    "supplier_anomalies": 25,
    "price_anomalies": 220,
    "logistics_anomalies": 34
  },
  "data_sources": {
    "demand_records": 90,
    "inventory_items": 15,
    "suppliers": 5,
    "price_records": 60,
    "logistics_records": 30
  },
  "mongodb_stats": {
    "sales_orders": 128,
    "inventory_items": 15,
    "suppliers": 5,
    "supplier_kpis": 5,
    "purchase_orders": 630,
    "risk_events": 25
  }
}
```

---

## Examples

### Example 1: Demand Spike Detection
```python
# Input: Daily demand data
demand_data = [
    {"date": "2026-02-20", "demand": 100},
    {"date": "2026-02-21", "demand": 120},
    {"date": "2026-02-22", "demand": 500},  # Spike
    {"date": "2026-02-23", "demand": 110}
]

# Detection Process
1. Calculate rolling mean: ~110
2. Calculate rolling std: ~150
3. Compute z-score: (500-110)/150 = 2.6
4. Compare to threshold (2.5): 2.6 > 2.5 → ANOMALY

# Output
{
  "type": "statistical_anomaly",
  "severity": "high",
  "value": 500,
  "threshold": 2.0,
  "z_score": 2.6
}
```

### Example 2: Stockout Risk Detection
```python
# Input: Inventory data
inventory_item = {
    "product_id": "PROD-001",
    "quantity": 5,
    "reorder_point": 20,
    "days_since_last_sale": 200
}

# Detection Process
1. Check stock level: 5 <= 20 → STOCKOUT RISK
2. Determine severity: 5 > 0 → HIGH (not critical)
3. Calculate days since last sale: 200 > 180 → OBSOLESCENCE RISK

# Output: Two anomalies detected
{
  "type": "stockout_risk",
  "severity": "high",
  "description": "Stock level critically low"
},
{
  "type": "obsolescence_risk", 
  "severity": "medium",
  "description": "Potential obsolescence: 200 days since last sale"
}
```

### Example 3: Supplier Performance Detection
```python
# Input: Supplier KPIs
supplier_kpis = {
    "supplier_id": "SUP-001",
    "on_time_delivery_rate": 0.45,  # 45% on-time
    "quality_score": 0.42,         # 42% quality
    "financial_risk_score": 0.85    # 85% financial risk
}

# Detection Process
1. Check delivery performance: 0.45 < 0.8 → PERFORMANCE ANOMALY
2. Check quality score: 0.42 < 0.9 → QUALITY ANOMALY  
3. Check financial risk: 0.85 > 0.8 → FINANCIAL RISK ANOMALY

# Output: Three anomalies detected
{
  "type": "performance_anomaly",
  "severity": "critical",
  "value": 0.45,
  "threshold": 0.8
},
{
  "type": "performance_anomaly", 
  "severity": "critical",
  "value": 0.42,
  "threshold": 0.9
},
{
  "type": "financial_risk",
  "severity": "high",
  "description": "High financial risk detected"
}
```

---

## Quick Reference

### Anomaly Types Summary
| Domain | Anomaly Types | Detection Methods | Data Source |
|--------|---------------|------------------|-------------|
| **Demand** | Spikes, Drops, Pattern Breaks | Z-score, Isolation Forest, Time Series | sales_orders |
| **Inventory** | Stockout, Overstock, Obsolescence | Threshold-based, Time Analysis | inventory_items |
| **Supplier** | Performance, Financial, Dependency | Threshold-based, ML Analysis | suppliers, supplier_kpis |
| **Price** | Spikes, Volatility, Inconsistencies | Z-score, IQR, Statistical | purchase_orders |
| **Logistics** | Delays, Performance, Volume | Threshold-based, Statistical | purchase_orders |

### Severity Classification
- **Critical**: Immediate action required (stockouts, major delays)
- **High**: Significant business impact (performance issues, financial risks)
- **Medium**: Moderate impact (trend changes, minor delays)
- **Low**: Monitoring required (minor fluctuations)

### Detection Algorithm Selection
- **Statistical**: Simple patterns, clear thresholds
- **Machine Learning**: Complex patterns, multi-dimensional data
- **Time Series**: Temporal patterns, seasonal data
- **Ensemble**: Combining multiple methods for accuracy

---

*Last Updated: February 27, 2026*
*Version: 2.0.0 - Data Workflow & Anomaly Types Focus*
*Author: SupplyMind AI Team*
