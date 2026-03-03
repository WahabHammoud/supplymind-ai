import numpy as np
import pandas as pd
from scipy import stats
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class StatisticalAnomalyDetector:
    """Statistical methods for anomaly detection"""
    
    def __init__(self):
        self.method_params = {
            'z_score': {'threshold': 2.5},
            'iqr': {'multiplier': 1.5},
            'modified_z_score': {'threshold': 3.5},
            'grubbs_test': {'alpha': 0.05}
        }
    
    def detect_z_score_anomalies(self, data: List[float], threshold: Optional[float] = None) -> List[int]:
        """Detect anomalies using Z-score method"""
        if threshold is None:
            threshold = self.method_params['z_score']['threshold']
            
        if len(data) < 3:
            return []
        
        data_array = np.array(data)
        mean_val = np.mean(data_array)
        std_val = np.std(data_array)
        
        if std_val == 0:
            return []
        
        z_scores = np.abs((data_array - mean_val) / std_val)
        anomaly_indices = np.where(z_scores > threshold)[0]
        
        return anomaly_indices.tolist()
    
    def detect_iqr_anomalies(self, data: List[float], multiplier: Optional[float] = None) -> List[int]:
        """Detect anomalies using Interquartile Range method"""
        if multiplier is None:
            multiplier = self.method_params['iqr']['multiplier']
            
        if len(data) < 4:
            return []
        
        data_array = np.array(data)
        Q1 = np.percentile(data_array, 25)
        Q3 = np.percentile(data_array, 75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR
        
        anomaly_indices = np.where((data_array < lower_bound) | (data_array > upper_bound))[0]
        
        return anomaly_indices.tolist()
    
    def detect_modified_z_score_anomalies(self, data: List[float], threshold: Optional[float] = None) -> List[int]:
        """Detect anomalies using Modified Z-score method (more robust to outliers)"""
        if threshold is None:
            threshold = self.method_params['modified_z_score']['threshold']
            
        if len(data) < 3:
            return []
        
        data_array = np.array(data)
        median = np.median(data_array)
        mad = np.median(np.abs(data_array - median))
        
        if mad == 0:
            return []
        
        modified_z_scores = 0.6745 * (data_array - median) / mad
        anomaly_indices = np.where(np.abs(modified_z_scores) > threshold)[0]
        
        return anomaly_indices.tolist()
    
    def detect_grubbs_anomalies(self, data: List[float], alpha: Optional[float] = None) -> List[int]:
        """Detect anomalies using Grubbs' test for outliers"""
        if alpha is None:
            alpha = self.method_params['grubbs_test']['alpha']
            
        if len(data) < 3:
            return []
        
        data_array = np.array(data)
        n = len(data_array)
        anomaly_indices = []
        
        # Perform Grubbs' test iteratively
        data_copy = data_array.copy()
        original_indices = list(range(n))
        
        while True:
            mean_val = np.mean(data_copy)
            std_val = np.std(data_copy)
            
            if std_val == 0:
                break
            
            # Calculate test statistic
            test_statistic = np.max(np.abs(data_copy - mean_val)) / std_val
            
            # Calculate critical value
            t_critical = stats.t.ppf(1 - alpha/(2*n), n-2)
            critical_value = ((n-1) * np.sqrt(t_critical**2)) / np.sqrt(n * (n-2 + t_critical**2))
            
            if test_statistic > critical_value:
                # Find the outlier
                outlier_idx = np.argmax(np.abs(data_copy - mean_val))
                anomaly_indices.append(original_indices[outlier_idx])
                
                # Remove the outlier and continue
                data_copy = np.delete(data_copy, outlier_idx)
                original_indices.pop(outlier_idx)
                n -= 1
                
                if n < 3:
                    break
            else:
                break
        
        return anomaly_indices
    
    def detect_seasonal_anomalies(self, data: List[Dict], date_col: str, value_col: str, 
                                 seasonal_period: int = 7) -> List[Dict]:
        """Detect anomalies considering seasonal patterns"""
        if len(data) < seasonal_period * 2:
            return []
        
        df = pd.DataFrame(data)
        df[date_col] = pd.to_datetime(df[date_col])
        
        anomalies = []
        
        # Group by seasonal period (e.g., day of week)
        df['seasonal_group'] = df[date_col].dt.dayofweek
        
        for group in df['seasonal_group'].unique():
            group_data = df[df['seasonal_group'] == group]
            
            if len(group_data) < 3:
                continue
            
            values = group_data[value_col].values
            indices = group_data.index.tolist()
            
            # Use modified Z-score for seasonal groups
            anomaly_indices = self.detect_modified_z_score_anomalies(values.tolist())
            
            for local_idx in anomaly_indices:
                global_idx = indices[local_idx]
                anomalies.append({
                    'index': global_idx,
                    'date': df.loc[global_idx, date_col].strftime('%Y-%m-%d'),
                    'value': df.loc[global_idx, value_col],
                    'seasonal_group': group,
                    'method': 'seasonal_modified_z_score'
                })
        
        return anomalies
    
    def detect_trend_anomalies(self, data: List[Dict], date_col: str, value_col: str,
                            window_size: int = 14) -> List[Dict]:
        """Detect anomalies based on trend deviations"""
        if len(data) < window_size * 2:
            return []
        
        df = pd.DataFrame(data)
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)
        
        anomalies = []
        
        # Calculate rolling trend
        df['trend'] = df[value_col].rolling(window=window_size, min_periods=1).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0
        )
        
        # Calculate trend change points
        df['trend_change'] = df['trend'].diff()
        
        # Detect significant trend changes
        trend_std = df['trend_change'].std()
        if trend_std > 0:
            threshold = 2 * trend_std
            significant_changes = df[np.abs(df['trend_change']) > threshold]
            
            for idx, row in significant_changes.iterrows():
                anomalies.append({
                    'index': idx,
                    'date': row[date_col].strftime('%Y-%m-%d'),
                    'value': row[value_col],
                    'trend_change': row['trend_change'],
                    'method': 'trend_deviation'
                })
        
        return anomalies
    
    def calculate_anomaly_scores(self, data: List[float], method: str = 'ensemble') -> List[float]:
        """Calculate anomaly scores for each data point"""
        if len(data) < 3:
            return [0.0] * len(data)
        
        data_array = np.array(data)
        scores = np.zeros(len(data_array))
        
        if method == 'z_score':
            mean_val = np.mean(data_array)
            std_val = np.std(data_array)
            if std_val > 0:
                scores = np.abs((data_array - mean_val) / std_val)
        
        elif method == 'iqr':
            Q1 = np.percentile(data_array, 25)
            Q3 = np.percentile(data_array, 75)
            IQR = Q3 - Q1
            if IQR > 0:
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                scores = np.maximum(
                    (lower_bound - data_array) / IQR,
                    (data_array - upper_bound) / IQR
                )
                scores = np.maximum(scores, 0)
        
        elif method == 'modified_z_score':
            median = np.median(data_array)
            mad = np.median(np.abs(data_array - median))
            if mad > 0:
                scores = np.abs(0.6745 * (data_array - median) / mad)
        
        elif method == 'ensemble':
            # Combine multiple methods
            z_scores = self.calculate_anomaly_scores(data, 'z_score')
            iqr_scores = self.calculate_anomaly_scores(data, 'iqr')
            modified_z_scores = self.calculate_anomaly_scores(data, 'modified_z_score')
            
            # Normalize and combine
            z_scores = z_scores / np.max(z_scores) if np.max(z_scores) > 0 else z_scores
            iqr_scores = iqr_scores / np.max(iqr_scores) if np.max(iqr_scores) > 0 else iqr_scores
            modified_z_scores = modified_z_scores / np.max(modified_z_scores) if np.max(modified_z_scores) > 0 else modified_z_scores
            
            scores = (z_scores + iqr_scores + modified_z_scores) / 3
        
        return scores.tolist()
    
    def adaptive_threshold_detection(self, data: List[float], base_threshold: float = 2.0,
                                   adaptation_factor: float = 0.1) -> Tuple[List[int], float]:
        """Detect anomalies with adaptive threshold"""
        if len(data) < 10:
            return [], base_threshold
        
        # Calculate initial anomaly scores
        scores = np.array(self.calculate_anomaly_scores(data, 'ensemble'))
        
        # Calculate data characteristics
        data_std = np.std(data)
        data_range = np.max(data) - np.min(data)
        
        # Adapt threshold based on data characteristics
        if data_std > data_range * 0.3:  # High volatility
            adaptive_threshold = base_threshold * 1.5
        elif data_std < data_range * 0.1:  # Low volatility
            adaptive_threshold = base_threshold * 0.8
        else:
            adaptive_threshold = base_threshold
        
        # Apply threshold
        anomaly_indices = np.where(scores > adaptive_threshold)[0]
        
        return anomaly_indices.tolist(), adaptive_threshold
