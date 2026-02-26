import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.decomposition import PCA
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class TimeSeriesAnomalyDetector:
    """Time series specific anomaly detection methods"""
    
    def __init__(self):
        self.scaler = MinMaxScaler()
        self.pca = PCA(n_components=0.95)  # Keep 95% variance
        
    def detect_seasonal_decomposition_anomalies(self, data: List[Dict], 
                                               date_col: str, value_col: str,
                                               seasonal_period: int = 7) -> List[Dict]:
        """Detect anomalies using seasonal decomposition"""
        try:
            if len(data) < seasonal_period * 2:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            # Simple seasonal decomposition (trend + seasonal + residual)
            series = df[value_col].values
            
            # Calculate trend using moving average
            trend = pd.Series(series).rolling(window=seasonal_period, center=True).mean()
            trend = trend.fillna(method='bfill').fillna(method='ffill')
            
            # Calculate seasonal component
            seasonal = np.zeros_like(series)
            for i in range(seasonal_period):
                indices = np.arange(i, len(series), seasonal_period)
                if len(indices) > 1:
                    seasonal[indices] = np.mean(series[indices] - trend.iloc[indices])
            
            # Calculate residuals
            residuals = series - trend - seasonal
            
            # Detect anomalies in residuals
            residual_std = np.std(residuals)
            if residual_std == 0:
                return []
            
            threshold = 2.5 * residual_std
            anomaly_indices = np.where(np.abs(residuals) > threshold)[0]
            
            anomalies = []
            for idx in anomaly_indices:
                anomalies.append({
                    'index': idx,
                    'date': df.loc[idx, date_col].strftime('%Y-%m-%d'),
                    'value': df.loc[idx, value_col],
                    'residual': residuals[idx],
                    'threshold': threshold,
                    'method': 'seasonal_decomposition',
                    'severity': 'high' if abs(residuals[idx]) > 3 * residual_std else 'medium'
                })
            
            return anomalies
            
        except Exception as e:
            print(f"Seasonal decomposition error: {e}")
            return []
    
    def detect_change_point_anomalies(self, data: List[Dict], date_col: str, 
                                    value_col: str, window_size: int = 14) -> List[Dict]:
        """Detect change points in time series"""
        try:
            if len(data) < window_size * 2:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            series = df[value_col].values
            anomalies = []
            
            # Calculate change points using statistical tests
            for i in range(window_size, len(series) - window_size):
                # Before and after windows
                before_window = series[i-window_size:i]
                after_window = series[i:i+window_size]
                
                # Calculate means and standard deviations
                before_mean, before_std = np.mean(before_window), np.std(before_window)
                after_mean, after_std = np.mean(after_window), np.std(after_window)
                
                # Calculate change magnitude
                if before_std > 0 and after_std > 0:
                    change_magnitude = abs(after_mean - before_mean) / np.sqrt(before_std**2 + after_std**2)
                    
                    # Threshold for significant change
                    if change_magnitude > 2.0:
                        anomalies.append({
                            'index': i,
                            'date': df.loc[i, date_col].strftime('%Y-%m-%d'),
                            'value': df.loc[i, value_col],
                            'change_magnitude': change_magnitude,
                            'before_mean': before_mean,
                            'after_mean': after_mean,
                            'method': 'change_point',
                            'severity': 'high' if change_magnitude > 3.0 else 'medium'
                        })
            
            return anomalies
            
        except Exception as e:
            print(f"Change point detection error: {e}")
            return []
    
    def detect_pattern_anomalies(self, data: List[Dict], date_col: str, 
                               value_col: str, pattern_length: int = 7) -> List[Dict]:
        """Detect anomalies in recurring patterns"""
        try:
            if len(data) < pattern_length * 3:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            series = df[value_col].values
            anomalies = []
            
            # Extract all possible patterns of given length
            patterns = []
            for i in range(len(series) - pattern_length + 1):
                pattern = series[i:i+pattern_length]
                patterns.append((i, pattern))
            
            if len(patterns) < 5:
                return []
            
            # Calculate pattern similarity matrix
            pattern_similarities = []
            for i, (idx1, pattern1) in enumerate(patterns):
                similarities = []
                for j, (idx2, pattern2) in enumerate(patterns):
                    if i != j:
                        # Calculate pattern similarity using correlation
                        if np.std(pattern1) > 0 and np.std(pattern2) > 0:
                            correlation = np.corrcoef(pattern1, pattern2)[0, 1]
                            if not np.isnan(correlation):
                                similarities.append(correlation)
                        else:
                            similarities.append(0)
                
                pattern_similarities.append((idx1, np.mean(similarities)))
            
            # Detect patterns with low similarity (potential anomalies)
            similarity_scores = [score for _, score in pattern_similarities]
            mean_similarity = np.mean(similarity_scores)
            std_similarity = np.std(similarity_scores)
            
            if std_similarity > 0:
                threshold = mean_similarity - 1.5 * std_similarity
                
                for idx, similarity in pattern_similarities:
                    if similarity < threshold:
                        anomalies.append({
                            'index': idx,
                            'date': df.loc[idx, date_col].strftime('%Y-%m-%d'),
                            'value': df.loc[idx, value_col],
                            'pattern_similarity': similarity,
                            'threshold': threshold,
                            'method': 'pattern_anomaly',
                            'severity': 'high' if similarity < mean_similarity - 2 * std_similarity else 'medium'
                        })
            
            return anomalies
            
        except Exception as e:
            print(f"Pattern anomaly detection error: {e}")
            return []
    
    def detect_frequency_anomalies(self, data: List[Dict], date_col: str, 
                                 value_col: str) -> List[Dict]:
        """Detect anomalies in frequency domain"""
        try:
            if len(data) < 20:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            series = df[value_col].values
            
            # Apply FFT to get frequency components
            fft_values = np.fft.fft(series)
            fft_freq = np.fft.fftfreq(len(series))
            
            # Get power spectral density
            psd = np.abs(fft_values) ** 2
            
            # Detect anomalies in frequency domain
            anomalies = []
            
            # Look for unusual high-frequency components
            high_freq_mask = np.abs(fft_freq) > 0.1  # High frequency threshold
            high_freq_psd = psd[high_freq_mask]
            
            if len(high_freq_psd) > 0:
                high_freq_threshold = np.mean(high_freq_psd) + 2 * np.std(high_freq_psd)
                
                for i, (freq, power) in enumerate(zip(fft_freq, psd)):
                    if abs(freq) > 0.1 and power > high_freq_threshold:
                        # Find corresponding time index
                        time_idx = i
                        if time_idx < len(df):
                            anomalies.append({
                                'index': time_idx,
                                'date': df.loc[time_idx, date_col].strftime('%Y-%m-%d'),
                                'value': df.loc[time_idx, value_col],
                                'frequency': freq,
                                'power': power,
                                'method': 'frequency_anomaly',
                                'severity': 'high' if power > high_freq_threshold * 1.5 else 'medium'
                            })
            
            return anomalies
            
        except Exception as e:
            print(f"Frequency anomaly detection error: {e}")
            return []
    
    def detect_lstm_anomalies(self, data: List[Dict], date_col: str, 
                            value_col: str, sequence_length: int = 10) -> List[Dict]:
        """Detect anomalies using LSTM autoencoder (simplified version)"""
        try:
            if len(data) < sequence_length * 3:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            series = df[value_col].values.reshape(-1, 1)
            
            # Normalize data
            series_scaled = self.scaler.fit_transform(series)
            
            # Create sequences
            sequences = []
            for i in range(len(series_scaled) - sequence_length + 1):
                sequences.append(series_scaled[i:i+sequence_length])
            
            sequences = np.array(sequences)
            
            # Simple reconstruction using moving average (simplified LSTM)
            reconstructed = np.zeros_like(sequences)
            for i, seq in enumerate(sequences):
                # Use weighted average as reconstruction (simplified autoencoder)
                weights = np.exp(-np.arange(sequence_length) / 5)
                weights = weights / weights.sum()
                reconstructed[i] = np.mean(seq) * weights.reshape(-1, 1)
            
            # Calculate reconstruction error
            reconstruction_errors = np.mean(np.square(sequences - reconstructed), axis=1)
            
            # Detect anomalies based on reconstruction error
            error_threshold = np.mean(reconstruction_errors) + 2 * np.std(reconstruction_errors)
            anomaly_indices = np.where(reconstruction_errors > error_threshold)[0]
            
            anomalies = []
            for idx in anomaly_indices:
                # Map back to original data index
                original_idx = idx + sequence_length - 1
                if original_idx < len(df):
                    anomalies.append({
                        'index': original_idx,
                        'date': df.loc[original_idx, date_col].strftime('%Y-%m-%d'),
                        'value': df.loc[original_idx, value_col],
                        'reconstruction_error': reconstruction_errors[idx],
                        'threshold': error_threshold,
                        'method': 'lstm_autoencoder',
                        'severity': 'high' if reconstruction_errors[idx] > error_threshold * 1.5 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"LSTM anomaly detection error: {e}")
            return []
    
    def detect_multivariate_time_series_anomalies(self, data: pd.DataFrame, 
                                                date_col: str, 
                                                value_columns: List[str]) -> List[Dict]:
        """Detect anomalies in multivariate time series"""
        try:
            if len(data) < 20:
                return []
            
            df = data.copy()
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            # Select and prepare multivariate data
            multivariate_data = df[value_columns].dropna()
            
            if len(multivariate_data) < 10:
                return []
            
            # Normalize data
            data_scaled = self.scaler.fit_transform(multivariate_data)
            
            # Apply PCA for dimensionality reduction
            data_pca = self.pca.fit_transform(data_scaled)
            
            # Detect anomalies in PCA space using isolation forest
            from sklearn.ensemble import IsolationForest
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            
            predictions = iso_forest.fit_predict(data_pca)
            scores = iso_forest.decision_function(data_pca)
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:  # Anomaly
                    original_idx = multivariate_data.index[i]
                    anomalies.append({
                        'index': original_idx,
                        'date': df.loc[original_idx, date_col].strftime('%Y-%m-%d'),
                        'values': multivariate_data.iloc[i].to_dict(),
                        'pca_values': data_pca[i].tolist(),
                        'score': score,
                        'method': 'multivariate_pca_isolation_forest',
                        'severity': 'high' if score < -0.1 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Multivariate time series anomaly detection error: {e}")
            return []
    
    def detect_cyclical_anomalies(self, data: List[Dict], date_col: str, 
                                value_col: str, cycle_length: int = 24) -> List[Dict]:
        """Detect anomalies in cyclical patterns (e.g., hourly, daily cycles)"""
        try:
            if len(data) < cycle_length * 2:
                return []
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            # Extract cyclical component
            df['cycle_position'] = df[date_col].dt.hour % cycle_length  # For hourly cycles
            
            anomalies = []
            
            # For each position in the cycle, calculate expected range
            for position in range(cycle_length):
                cycle_data = df[df['cycle_position'] == position]
                
                if len(cycle_data) < 3:
                    continue
                
                values = cycle_data[value_col].values
                mean_val = np.mean(values)
                std_val = np.std(values)
                
                if std_val == 0:
                    continue
                
                # Detect outliers in this cycle position
                threshold = 2.5 * std_val
                outlier_mask = np.abs(values - mean_val) > threshold
                
                for idx in cycle_data.index[outlier_mask]:
                    anomalies.append({
                        'index': idx,
                        'date': df.loc[idx, date_col].strftime('%Y-%m-%d'),
                        'value': df.loc[idx, value_col],
                        'cycle_position': position,
                        'expected_mean': mean_val,
                        'deviation': df.loc[idx, value_col] - mean_val,
                        'threshold': threshold,
                        'method': 'cyclical_anomaly',
                        'severity': 'high' if abs(df.loc[idx, value_col] - mean_val) > 3 * std_val else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Cyclical anomaly detection error: {e}")
            return []
    
    def calculate_time_series_features(self, data: List[Dict], date_col: str, 
                                     value_col: str) -> Dict:
        """Calculate comprehensive time series features for anomaly detection"""
        try:
            if len(data) < 10:
                return {}
            
            df = pd.DataFrame(data)
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col)
            
            series = df[value_col].values
            
            features = {
                'length': len(series),
                'mean': np.mean(series),
                'std': np.std(series),
                'min': np.min(series),
                'max': np.max(series),
                'range': np.max(series) - np.min(series),
                'cv': np.std(series) / np.mean(series) if np.mean(series) != 0 else 0,
                'skewness': float(pd.Series(series).skew()),
                'kurtosis': float(pd.Series(series).kurtosis()),
            }
            
            # Trend features
            x = np.arange(len(series))
            trend_coeff = np.polyfit(x, series, 1)[0]
            features['trend_slope'] = trend_coeff
            features['trend_direction'] = 'increasing' if trend_coeff > 0 else 'decreasing'
            
            # Seasonality features
            if len(series) >= 24:
                # Daily seasonality (if hourly data)
                daily_autocorr = np.corrcoef(series[:-24], series[24:])[0, 1]
                features['daily_seasonality'] = daily_autocorr if not np.isnan(daily_autocorr) else 0
            
            if len(series) >= 7:
                # Weekly seasonality (if daily data)
                weekly_autocorr = np.corrcoef(series[:-7], series[7:])[0, 1]
                features['weekly_seasonality'] = weekly_autocorr if not np.isnan(weekly_autocorr) else 0
            
            # Volatility features
            returns = np.diff(series) / series[:-1]
            features['volatility'] = np.std(returns) if len(returns) > 0 else 0
            features['max_drawdown'] = self._calculate_max_drawdown(series)
            
            return features
            
        except Exception as e:
            print(f"Feature calculation error: {e}")
            return {}
    
    def _calculate_max_drawdown(self, series: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        if len(series) < 2:
            return 0.0
        
        peak = series[0]
        max_drawdown = 0.0
        
        for value in series[1:]:
            if value > peak:
                peak = value
            else:
                drawdown = (peak - value) / peak
                max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
