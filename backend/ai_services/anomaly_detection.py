import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from datetime import datetime, timedelta
import warnings
from typing import List, Dict, Tuple, Optional, Any
warnings.filterwarnings('ignore')

class SupplyChainAnomalyDetector:
    def __init__(self):
        self.scaler = StandardScaler()
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.one_class_svm = OneClassSVM(nu=0.1, kernel='rbf')
        self.dbscan = DBSCAN(eps=0.5, min_samples=5)
        self.is_trained = False
        
    def detect_demand_anomalies(self, demand_data: List[Dict], threshold: float = 2.0) -> List[Dict]:
        """Detect anomalies in demand patterns using multiple methods"""
        if not demand_data:
            return []
            
        df = pd.DataFrame(demand_data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        anomalies = []
        
        # Method 1: Statistical Z-score detection
        z_score_anomalies = self._detect_z_score_anomalies(df, 'demand', threshold)
        anomalies.extend(z_score_anomalies)
        
        # Method 2: IQR (Interquartile Range) detection
        iqr_anomalies = self._detect_iqr_anomalies(df, 'demand')
        anomalies.extend(iqr_anomalies)
        
        # Method 3: Moving average deviation
        ma_anomalies = self._detect_moving_average_anomalies(df, 'demand')
        anomalies.extend(ma_anomalies)
        
        # Method 4: ML-based detection if enough data
        if len(df) > 30:
            ml_anomalies = self._detect_ml_demand_anomalies(df)
            anomalies.extend(ml_anomalies)
        
        # Remove duplicates and consolidate
        consolidated_anomalies = self._consolidate_anomalies(anomalies)
        
        return consolidated_anomalies
    
    def detect_inventory_anomalies(self, inventory_data: List[Dict]) -> List[Dict]:
        """Detect anomalies in inventory levels"""
        if not inventory_data:
            return []
            
        df = pd.DataFrame(inventory_data)
        anomalies = []
        
        for _, item in df.iterrows():
            item_anomalies = []
            
            # Stockout risk anomaly
            current_stock = item.get('quantity_on_hand', 0)
            reorder_point = item.get('reorder_point', 0)
            
            if current_stock <= reorder_point:
                item_anomalies.append({
                    'type': 'stockout_risk',
                    'severity': 'critical' if current_stock == 0 else 'high',
                    'item_id': item.get('id'),
                    'item_name': item.get('name'),
                    'current_stock': current_stock,
                    'reorder_point': reorder_point,
                    'description': f"Stock level critically low for {item.get('name')}"
                })
            
            # Overstock anomaly
            if current_stock > reorder_point * 5:
                item_anomalies.append({
                    'type': 'overstock',
                    'severity': 'medium',
                    'item_id': item.get('id'),
                    'item_name': item.get('name'),
                    'current_stock': current_stock,
                    'optimal_level': reorder_point * 2,
                    'description': f"Excessive inventory levels for {item.get('name')}"
                })
            
            # Obsolescence risk
            days_since_last_sale = item.get('days_since_last_sale', 0)
            if days_since_last_sale > 180:  # 6 months
                item_anomalies.append({
                    'type': 'obsolescence_risk',
                    'severity': 'high' if days_since_last_sale > 365 else 'medium',
                    'item_id': item.get('id'),
                    'item_name': item.get('name'),
                    'days_since_last_sale': days_since_last_sale,
                    'description': f"Potential obsolescence risk for {item.get('name')}"
                })
            
            anomalies.extend(item_anomalies)
        
        return anomalies
    
    def detect_supplier_anomalies(self, supplier_data: List[Dict], performance_data: List[Dict]) -> List[Dict]:
        """Detect anomalies in supplier performance using enhanced data-driven methods"""
        
        # Import the enhanced detector
        try:
            from enhanced_supplier_anomaly_detection import EnhancedSupplierAnomalyDetector
            enhanced_detector = EnhancedSupplierAnomalyDetector()
            
            # Convert data to SupplierKPI format
            supplier_kpis = self._convert_to_supplier_kpis(performance_data)
            
            if not supplier_kpis:
                return []
            
            # Get supplier ID from first record
            supplier_id = supplier_kpis[0].supplier_id if supplier_kpis else None
            if not supplier_id:
                return []
            
            # Detect anomalies using enhanced methods
            enhanced_anomalies = enhanced_detector.detect_supplier_anomalies(
                supplier_kpis=supplier_kpis,
                supplier_id=str(supplier_id),
                peer_group_kpis=self._get_peer_group_kpis(supplier_id, supplier_data),
                context=None  # Could be enhanced to include context
            )
            
            # Convert enhanced anomalies to the expected format
            legacy_anomalies = []
            for anomaly in enhanced_anomalies:
                legacy_anomaly = {
                    'type': 'performance_anomaly',
                    'metric': anomaly.metric_name,
                    'severity': anomaly.severity,
                    'supplier_id': anomaly.supplier_id,
                    'supplier_name': self._get_supplier_name(anomaly.supplier_id, supplier_data),
                    'value': anomaly.current_value,
                    'threshold': anomaly.baseline_value,
                    'description': anomaly.explanation,
                    'anomaly_score': anomaly.anomaly_score,
                    'confidence': anomaly.confidence_score,
                    'detection_methods': anomaly.detection_methods,
                    'baseline_value': anomaly.baseline_value,
                    'peer_group_deviation': anomaly.peer_group_deviation,
                    'seasonal_deviation': anomaly.seasonal_deviation,
                    'trend_deviation': anomaly.trend_deviation
                }
                legacy_anomalies.append(legacy_anomaly)
            
            return legacy_anomalies
            
        except ImportError:
            # Fallback to original method if enhanced detector is not available
            return self._detect_supplier_anomalies_legacy(supplier_data, performance_data)
    
    def _convert_to_supplier_kpis(self, performance_data: List[Dict]) -> List:
        """Convert performance data to SupplierKPI format"""
        try:
            from shared.models import SupplierKPI
            from uuid import uuid4
            
            supplier_kpis = []
            for record in performance_data:
                # Create SupplierKPI object
                kpi_data = {
                    'id': record.get('id', str(uuid4())),
                    'supplier_id': record.get('supplier_id') or record.get('id'),
                    'kpi_date': self._parse_date(record.get('kpi_date', record.get('date', datetime.now()))),
                    'on_time_delivery_rate': record.get('on_time_delivery_rate'),
                    'quality_score': record.get('quality_score'),
                    'lead_time_days': record.get('lead_time_days', record.get('avg_lead_time')),
                    'fulfillment_rate': record.get('fulfillment_rate'),
                    'backlog_orders': record.get('backlog_orders'),
                    'total_orders': record.get('total_orders'),
                    'on_time_orders': record.get('on_time_orders'),
                    'total_value': record.get('total_value'),
                    'financial_risk_score': record.get('financial_risk_score'),
                    'dependency_ratio': record.get('dependency_ratio'),
                    'data_completeness': record.get('data_completeness', 1.0),
                    'calculation_method': record.get('calculation_method', 'aggregated'),
                    'confidence_score': record.get('confidence_score', 0.8)
                }
                
                supplier_kpi = SupplierKPI(**kpi_data)
                supplier_kpis.append(supplier_kpi)
            
            return supplier_kpis
            
        except ImportError:
            return []
    
    def _get_peer_group_kpis(self, supplier_id: str, supplier_data: List[Dict]) -> List:
        """Get KPIs for peer group analysis"""
        try:
            from shared.models import SupplierKPI
            from uuid import uuid4
            
            peer_kpis = []
            
            # Find peer suppliers (same industry/region for simplicity)
            current_supplier = next((s for s in supplier_data if s.get('id') == supplier_id), None)
            if not current_supplier:
                return []
            
            # Simple peer grouping by country
            supplier_country = current_supplier.get('country', 'Unknown')
            peer_suppliers = [s for s in supplier_data if s.get('country') == supplier_country and s.get('id') != supplier_id]
            
            # Create KPIs for peer suppliers
            for peer in peer_suppliers:
                peer_kpi_data = {
                    'id': str(uuid4()),
                    'supplier_id': peer.get('id'),
                    'kpi_date': datetime.now(),
                    'on_time_delivery_rate': peer.get('on_time_delivery_rate'),
                    'quality_score': peer.get('quality_score'),
                    'lead_time_days': peer.get('lead_time_days'),
                    'fulfillment_rate': peer.get('fulfillment_rate'),
                    'financial_risk_score': peer.get('financial_risk_score'),
                    'dependency_ratio': peer.get('dependency_ratio'),
                    'data_completeness': 1.0,
                    'calculation_method': 'peer_group',
                    'confidence_score': 0.7
                }
                
                peer_kpi = SupplierKPI(**peer_kpi_data)
                peer_kpis.append(peer_kpi)
            
            return peer_kpis
            
        except ImportError:
            return []
    
    def _get_supplier_name(self, supplier_id: str, supplier_data: List[Dict]) -> str:
        """Get supplier name from supplier data"""
        supplier = next((s for s in supplier_data if s.get('id') == supplier_id), None)
        return supplier.get('name', f"Supplier {supplier_id}") if supplier else f"Supplier {supplier_id}"
    
    def _parse_date(self, date_value: Any) -> datetime:
        """Parse date from various formats"""
        if isinstance(date_value, datetime):
            return date_value
        
        if isinstance(date_value, str):
            try:
                return datetime.fromisoformat(date_value.replace('Z', '+00:00'))
            except ValueError:
                try:
                    return datetime.strptime(date_value, '%Y-%m-%d')
                except ValueError:
                    return datetime.now()
        
        return datetime.now()
    
    def _detect_supplier_anomalies_legacy(self, supplier_data: List[Dict], performance_data: List[Dict]) -> List[Dict]:
        """Legacy anomaly detection method (fallback)"""
        anomalies = []
        
        # Analyze supplier performance metrics
        if performance_data:
            perf_df = pd.DataFrame(performance_data)

            # Row-level detection so each anomaly is tied to a concrete supplier_id.
            for _, perf in perf_df.iterrows():
                supplier_id = perf.get('id') or perf.get('supplier_id')
                supplier_name = perf.get('name', f"Supplier {supplier_id}") if supplier_id else perf.get('name', 'Unknown supplier')

                on_time_delivery_rate = perf.get('on_time_delivery_rate')
                if on_time_delivery_rate is not None and pd.notna(on_time_delivery_rate):
                    # Use adaptive threshold instead of fixed 0.8
                    threshold = self._calculate_adaptive_threshold(performance_data, 'on_time_delivery_rate', base_threshold=0.8)
                    if float(on_time_delivery_rate) < threshold:
                        anomalies.append({
                            'type': 'performance_anomaly',
                            'metric': 'delivery_performance',
                            'severity': 'critical' if float(on_time_delivery_rate) < threshold * 0.7 else 'high',
                            'supplier_id': supplier_id,
                            'supplier_name': supplier_name,
                            'value': float(on_time_delivery_rate),
                            'threshold': threshold,
                            'description': f"Low delivery_performance for {supplier_name}: {float(on_time_delivery_rate):.2f} (adaptive threshold: {threshold:.2f})"
                        })

                quality_score = perf.get('quality_score')
                if quality_score is not None and pd.notna(quality_score):
                    # Use adaptive threshold instead of fixed 0.9
                    threshold = self._calculate_adaptive_threshold(performance_data, 'quality_score', base_threshold=0.9)
                    if float(quality_score) < threshold:
                        anomalies.append({
                            'type': 'performance_anomaly',
                            'metric': 'quality_score',
                            'severity': 'critical' if float(quality_score) < threshold * 0.7 else 'high',
                            'supplier_id': supplier_id,
                            'supplier_name': supplier_name,
                            'value': float(quality_score),
                            'threshold': threshold,
                            'description': f"Low quality_score for {supplier_name}: {float(quality_score):.2f} (adaptive threshold: {threshold:.2f})"
                        })
        
        # Analyze supplier data for risk factors
        if supplier_data:
            supplier_df = pd.DataFrame(supplier_data)
            
            for _, supplier in supplier_df.iterrows():
                supplier_anomalies = []
                
                # Financial risk anomaly
                financial_risk = supplier.get('financial_risk_score', 0)
                if financial_risk > 70:
                    supplier_anomalies.append({
                        'type': 'financial_risk',
                        'severity': 'high' if financial_risk > 85 else 'medium',
                        'supplier_id': supplier.get('id'),
                        'supplier_name': supplier.get('name'),
                        'risk_score': financial_risk,
                        'description': f"High financial risk detected for {supplier.get('name')}"
                    })
                
                # Geographic risk anomaly
                country = supplier.get('country', '')
                geographic_risk = self._calculate_geographic_risk(country)
                if geographic_risk > 60:
                    supplier_anomalies.append({
                        'type': 'geographic_risk',
                        'severity': 'medium',
                        'supplier_id': supplier.get('id'),
                        'supplier_name': supplier.get('name'),
                        'country': country,
                        'risk_score': geographic_risk,
                        'description': f"Geographic risk factors for supplier in {country}"
                    })
                
                # Dependency risk
                dependency_ratio = supplier.get('dependency_ratio', 0)
                if dependency_ratio > 0.8:
                    supplier_anomalies.append({
                        'type': 'dependency_risk',
                        'severity': 'high',
                        'supplier_id': supplier.get('id'),
                        'supplier_name': supplier.get('name'),
                        'dependency_ratio': dependency_ratio,
                        'description': f"High dependency on single supplier {supplier.get('name')}"
                    })
                
                anomalies.extend(supplier_anomalies)
        
        return anomalies
    
    def _calculate_adaptive_threshold(self, performance_data: List[Dict], metric_name: str, base_threshold: float) -> float:
        """Calculate adaptive threshold based on data characteristics"""
        if not performance_data:
            return base_threshold
        
        # Extract metric values
        values = [record.get(metric_name) for record in performance_data if record.get(metric_name) is not None]
        
        if len(values) < 3:
            return base_threshold
        
        # Calculate data characteristics
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        if std_val == 0:
            return base_threshold
        
        # Calculate coefficient of variation
        cv = std_val / abs(mean_val) if mean_val != 0 else 0
        
        # Adjust threshold based on volatility
        if cv > 0.3:  # High volatility - more lenient threshold
            adaptive_threshold = base_threshold * 0.9
        elif cv < 0.1:  # Low volatility - stricter threshold
            adaptive_threshold = base_threshold * 1.1
        else:
            adaptive_threshold = base_threshold
        
        return adaptive_threshold
    
    def detect_price_anomalies(self, price_data: List[Dict]) -> List[Dict]:
        """Detect anomalies in price fluctuations"""
        if not price_data:
            return []
            
        df = pd.DataFrame(price_data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        anomalies = []
        
        # Price spike detection
        for item_id in df['item_id'].unique():
            item_data = df[df['item_id'] == item_id].copy()
            
            if len(item_data) < 2:
                continue
                
            # Calculate price changes
            item_data['price_change'] = item_data['price'].pct_change()
            
            # Detect significant price changes (>20%)
            significant_changes = item_data[abs(item_data['price_change']) > 0.2]
            
            for _, change in significant_changes.iterrows():
                anomalies.append({
                    'type': 'price_spike',
                    'severity': 'high' if abs(change['price_change']) > 0.5 else 'medium',
                    'item_id': item_id,
                    'item_name': change.get('item_name', f'Item {item_id}'),
                    'previous_price': change['price'] / (1 + change['price_change']),
                    'new_price': change['price'],
                    'price_change_percent': change['price_change'] * 100,
                    'date': change['date'].strftime('%Y-%m-%d'),
                    'description': f"Significant price change detected for {change.get('item_name', f'Item {item_id}')}"
                })
        
        return anomalies
    
    def detect_logistics_anomalies(self, logistics_data: List[Dict]) -> List[Dict]:
        """Detect anomalies in logistics and shipping"""
        anomalies = []
        
        if not logistics_data:
            return anomalies
            
        df = pd.DataFrame(logistics_data)
        
        # Detect on-time delivery rate anomalies
        on_time_rates = df['on_time_rate'].dropna()
        if len(on_time_rates) > 3:
            mean_rate = on_time_rates.mean()
            std_rate = on_time_rates.std()
            
            for _, logistics in df.iterrows():
                on_time_rate = logistics.get('on_time_rate', 0)
                
                # Low on-time delivery rate
                if on_time_rate < 0.8:  # Less than 80% on-time
                    anomalies.append({
                        'type': 'delivery_performance',
                        'severity': 'critical' if on_time_rate < 0.5 else 'high' if on_time_rate < 0.7 else 'medium',
                        'date': logistics.get('date'),
                        'on_time_rate': on_time_rate,
                        'total_shipments': logistics.get('total_shipments', 0),
                        'description': f"Low on-time delivery rate: {on_time_rate:.2f} (threshold: 0.80)"
                    })
        
        # Detect average delay anomalies
        avg_delays = df['avg_delay'].dropna()
        if len(avg_delays) > 3:
            mean_delay = avg_delays.mean()
            std_delay = avg_delays.std()
            
            for _, logistics in df.iterrows():
                avg_delay = logistics.get('avg_delay', 0)
                
                # High average delay
                if avg_delay > 3:  # More than 3 days average delay
                    anomalies.append({
                        'type': 'delivery_delay',
                        'severity': 'critical' if avg_delay > 10 else 'high' if avg_delay > 7 else 'medium',
                        'date': logistics.get('date'),
                        'avg_delay': avg_delay,
                        'total_shipments': logistics.get('total_shipments', 0),
                        'description': f"High average delivery delay: {avg_delay:.1f} days"
                    })
        
        # Detect shipment volume anomalies
        shipment_volumes = df['total_shipments'].dropna()
        if len(shipment_volumes) > 3:
            mean_volume = shipment_volumes.mean()
            std_volume = shipment_volumes.std()
            
            for _, logistics in df.iterrows():
                total_shipments = logistics.get('total_shipments', 0)
                
                # Unusual shipment volume (using Z-score)
                if std_volume > 0:
                    z_score = abs(total_shipments - mean_volume) / std_volume
                    if z_score > 2.5:  # Significant deviation
                        anomalies.append({
                            'type': 'shipment_volume_anomaly',
                            'severity': 'high' if z_score > 3.5 else 'medium',
                            'date': logistics.get('date'),
                            'total_shipments': total_shipments,
                            'z_score': z_score,
                            'description': f"Unusual shipment volume: {total_shipments} (z-score: {z_score:.2f})"
                        })
        
        return anomalies
    
    def _detect_z_score_anomalies(self, df: pd.DataFrame, column: str, threshold: float) -> List[Dict]:
        """Detect anomalies using Z-score method"""
        anomalies = []
        
        if column not in df.columns:
            return anomalies
            
        values = df[column].dropna()
        if len(values) < 3:
            return anomalies
            
        mean_val = values.mean()
        std_val = values.std()
        
        if std_val == 0:
            return anomalies
            
        z_scores = abs((values - mean_val) / std_val)
        anomaly_indices = z_scores > threshold
        
        for idx in df.index[anomaly_indices]:
            anomalies.append({
                'type': 'statistical_anomaly',
                'method': 'z_score',
                'severity': 'high' if z_scores[idx] > threshold * 1.5 else 'medium',
                'date': df.loc[idx, 'date'].strftime('%Y-%m-%d'),
                'value': df.loc[idx, column],
                'z_score': z_scores[idx],
                'threshold': threshold,
                'description': f"Z-score anomaly detected in {column}: {df.loc[idx, column]} (z-score: {z_scores[idx]:.2f})"
            })
        
        return anomalies
    
    def _detect_iqr_anomalies(self, df: pd.DataFrame, column: str) -> List[Dict]:
        """Detect anomalies using IQR method"""
        anomalies = []
        
        if column not in df.columns:
            return anomalies
            
        values = df[column].dropna()
        if len(values) < 4:
            return anomalies
            
        Q1 = values.quantile(0.25)
        Q3 = values.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        anomaly_mask = (values < lower_bound) | (values > upper_bound)
        
        for idx in df.index[anomaly_mask]:
            value = df.loc[idx, column]
            anomalies.append({
                'type': 'statistical_anomaly',
                'method': 'iqr',
                'severity': 'medium',
                'date': df.loc[idx, 'date'].strftime('%Y-%m-%d'),
                'value': value,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'description': f"IQR anomaly detected in {column}: {value} (bounds: [{lower_bound:.2f}, {upper_bound:.2f}])"
            })
        
        return anomalies
    
    def _detect_moving_average_anomalies(self, df: pd.DataFrame, column: str, window: int = 7) -> List[Dict]:
        """Detect anomalies using moving average"""
        anomalies = []
        
        if column not in df.columns or len(df) < window * 2:
            return anomalies
            
        df_copy = df.copy().sort_values('date')
        df_copy[f'{column}_ma'] = df_copy[column].rolling(window=window, min_periods=1).mean()
        df_copy[f'{column}_deviation'] = abs(df_copy[column] - df_copy[f'{column}_ma'])
        
        # Calculate threshold as 2 standard deviations of deviations
        deviations = df_copy[f'{column}_deviation'].dropna()
        if len(deviations) < 3:
            return anomalies
            
        threshold = deviations.std() * 2
        anomaly_mask = df_copy[f'{column}_deviation'] > threshold
        
        for idx in df_copy.index[anomaly_mask]:
            anomalies.append({
                'type': 'statistical_anomaly',
                'method': 'moving_average',
                'severity': 'medium',
                'date': df_copy.loc[idx, 'date'].strftime('%Y-%m-%d'),
                'value': df_copy.loc[idx, column],
                'moving_average': df_copy.loc[idx, f'{column}_ma'],
                'deviation': df_copy.loc[idx, f'{column}_deviation'],
                'threshold': threshold,
                'description': f"Moving average anomaly in {column}: {df_copy.loc[idx, column]} (MA: {df_copy.loc[idx, f'{column}_ma']:.2f})"
            })
        
        return anomalies
    
    def _detect_ml_demand_anomalies(self, df: pd.DataFrame) -> List[Dict]:
        """Detect anomalies using machine learning methods"""
        anomalies = []
        
        if 'demand' not in df.columns or len(df) < 30:
            return anomalies
            
        # Prepare features
        feature_df = df.copy()
        feature_df['day_of_week'] = feature_df['date'].dt.dayofweek
        feature_df['month'] = feature_df['date'].dt.month
        feature_df['demand_lag_1'] = feature_df['demand'].shift(1)
        feature_df['demand_lag_7'] = feature_df['demand'].shift(7)
        
        # Drop NaN values
        feature_df = feature_df.dropna()
        
        if len(feature_df) < 20:
            return anomalies
            
        features = ['demand', 'day_of_week', 'month', 'demand_lag_1', 'demand_lag_7']
        X = feature_df[features]
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Isolation Forest
        try:
            anomaly_labels = self.isolation_forest.fit_predict(X_scaled)
            anomaly_scores = self.isolation_forest.decision_function(X_scaled)
            
            for i, label in enumerate(anomaly_labels):
                if label == -1:  # Anomaly
                    idx = feature_df.index[i]
                    anomalies.append({
                        'type': 'ml_anomaly',
                        'method': 'isolation_forest',
                        'severity': 'high' if anomaly_scores[i] < -0.1 else 'medium',
                        'date': feature_df.loc[idx, 'date'].strftime('%Y-%m-%d'),
                        'value': feature_df.loc[idx, 'demand'],
                        'anomaly_score': anomaly_scores[i],
                        'description': f"Isolation Forest detected anomaly in demand: {feature_df.loc[idx, 'demand']}"
                    })
        except Exception as e:
            print(f"Isolation Forest error: {e}")
        
        return anomalies
    
    def _detect_performance_anomalies(self, values: List[float], metric_type: str, threshold: float) -> List[Dict]:
        """Detect performance metric anomalies"""
        anomalies = []
        
        if not values:
            return anomalies
            
        values_array = np.array(values)
        mean_val = np.mean(values_array)
        
        # Detect values below threshold
        low_indices = np.where(values_array < threshold)[0]
        
        for idx in low_indices:
            anomalies.append({
                'type': 'performance_anomaly',
                'metric': metric_type,
                'severity': 'critical' if values_array[idx] < threshold * 0.7 else 'high',
                'value': values_array[idx],
                'threshold': threshold,
                'description': f"Low {metric_type}: {values_array[idx]:.2f} (threshold: {threshold:.2f})"
            })
        
        return anomalies
    
    def _calculate_geographic_risk(self, country: str) -> float:
        """Calculate geographic risk based on country"""
        risk_map = {
            'China': 65, 'United States': 25, 'Germany': 20, 'Japan': 15,
            'India': 55, 'Brazil': 45, 'Mexico': 35, 'Canada': 15,
            'South Korea': 30, 'Taiwan': 40, 'Vietnam': 50, 'Russia': 75,
            'Ukraine': 85, 'Unknown': 50
        }
        return risk_map.get(country, 50)
    
    def _calculate_route_similarity(self, planned_route: List[str], actual_route: List[str]) -> float:
        """Calculate similarity between planned and actual routes"""
        if not planned_route or not actual_route:
            return 0.0
            
        # Simple Jaccard similarity
        planned_set = set(planned_route)
        actual_set = set(actual_route)
        
        intersection = len(planned_set.intersection(actual_set))
        union = len(planned_set.union(actual_set))
        
        return intersection / union if union > 0 else 0.0
    
    def _consolidate_anomalies(self, anomalies: List[Dict]) -> List[Dict]:
        """Remove duplicate anomalies and consolidate similar ones"""
        if not anomalies:
            return []
            
        # Sort by date and type
        anomalies.sort(key=lambda x: (x.get('date', ''), x.get('type', '')))
        
        consolidated = []
        seen = set()
        
        for anomaly in anomalies:
            # Create a unique key for similar anomalies
            key = (
                anomaly.get('date', ''),
                anomaly.get('type', ''),
                anomaly.get('item_id', ''),
                anomaly.get('supplier_id', '')
            )
            
            if key not in seen:
                consolidated.append(anomaly)
                seen.add(key)
        
        return consolidated
    
    def generate_anomaly_summary(self, anomalies: List[Dict]) -> Dict:
        """Generate summary statistics for detected anomalies"""
        if not anomalies:
            return {
                'total_anomalies': 0,
                'by_severity': {},
                'by_type': {},
                'recent_anomalies': []
            }
        
        # Count by severity
        severity_counts = {}
        for anomaly in anomalies:
            severity = anomaly.get('severity', 'unknown')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by type
        type_counts = {}
        for anomaly in anomalies:
            anomaly_type = anomaly.get('type', 'unknown')
            type_counts[anomaly_type] = type_counts.get(anomaly_type, 0) + 1
        
        # Get recent anomalies (last 7 days)
        recent_date = datetime.now() - timedelta(days=7)
        recent_anomalies = [
            anomaly for anomaly in anomalies
            if anomaly.get('date') and pd.to_datetime(anomaly['date']) > recent_date
        ]
        
        return {
            'total_anomalies': len(anomalies),
            'by_severity': severity_counts,
            'by_type': type_counts,
            'recent_anomalies': recent_anomalies[:10],  # Top 10 recent
            'critical_count': severity_counts.get('critical', 0),
            'high_count': severity_counts.get('high', 0),
            'medium_count': severity_counts.get('medium', 0),
            'low_count': severity_counts.get('low', 0)
        }

# Utility functions for generating mock data
def generate_mock_demand_data(days=90):
    """Generate mock demand data for testing"""
    import random
    
    data = []
    base_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        current_date = base_date + timedelta(days=i)
        
        # Simulate demand with seasonal patterns and occasional anomalies
        seasonal_factor = 1.0 + 0.3 * np.sin(2 * np.pi * current_date.timetuple().tm_yday / 365)
        weekly_factor = 1.0 + 0.2 * np.sin(2 * np.pi * current_date.weekday() / 7)
        
        base_demand = 100
        demand = int(base_demand * seasonal_factor * weekly_factor + random.gauss(0, 15))
        
        # Inject some anomalies
        if random.random() < 0.05:  # 5% chance of anomaly
            demand = int(demand * random.uniform(2.0, 4.0)) if random.random() < 0.5 else int(demand * random.uniform(0.2, 0.5))
        
        data.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'demand': max(0, demand)
        })
    
    return data

def generate_mock_price_data(days=60):
    """Generate mock price data for testing"""
    import random
    
    data = []
    base_date = datetime.now() - timedelta(days=days)
    items = ['SKU-10001', 'SKU-10002', 'SKU-10003']
    
    for item_id in items:
        base_price = random.uniform(50, 200)
        
        for i in range(days):
            current_date = base_date + timedelta(days=i)
            
            # Normal price fluctuation
            price_change = random.gauss(0, 0.05)  # 5% standard deviation
            
            # Occasional price spikes
            if random.random() < 0.03:  # 3% chance
                price_change = random.uniform(0.2, 0.5) if random.random() < 0.5 else random.uniform(-0.3, -0.2)
            
            new_price = base_price * (1 + price_change)
            base_price = new_price  # Update base price for next day
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'item_id': item_id,
                'item_name': f'Product {item_id}',
                'price': round(new_price, 2)
            })
    
    return data
