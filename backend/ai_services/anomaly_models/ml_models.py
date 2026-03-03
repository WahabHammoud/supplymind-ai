import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.svm import OneClassSVM
from sklearn.neighbors import LocalOutlierFactor
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from typing import List, Dict, Tuple, Optional, Any
import warnings
warnings.filterwarnings('ignore')

class MLAnomalyDetector:
    """Machine learning methods for anomaly detection"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.models = {
            'isolation_forest': IsolationForest(contamination=0.1, random_state=42),
            'one_class_svm': OneClassSVM(nu=0.1, kernel='rbf'),
            'local_outlier_factor': LocalOutlierFactor(n_neighbors=20, contamination=0.1),
            'dbscan': DBSCAN(eps=0.5, min_samples=5)
        }
        self.is_trained = False
        self.feature_columns = []
    
    def prepare_features(self, data: pd.DataFrame, target_column: str) -> np.ndarray:
        """Prepare features for ML models"""
        features = []
        
        # Basic statistical features
        features.append(data[target_column].values)
        
        # Lag features
        for lag in [1, 3, 7, 14]:
            lag_col = f'{target_column}_lag_{lag}'
            data[lag_col] = data[target_column].shift(lag)
            features.append(data[lag_col].fillna(0).values)
        
        # Rolling statistics
        for window in [3, 7, 14]:
            mean_col = f'{target_column}_rolling_mean_{window}'
            std_col = f'{target_column}_rolling_std_{window}'
            data[mean_col] = data[target_column].rolling(window=window).mean()
            data[std_col] = data[target_column].rolling(window=window).std()
            features.append(data[mean_col].fillna(data[target_column]).values)
            features.append(data[std_col].fillna(0).values)
        
        # Difference features
        diff_col = f'{target_column}_diff'
        data[diff_col] = data[target_column].diff()
        features.append(data[diff_col].fillna(0).values)
        
        # Percent change
        pct_col = f'{target_column}_pct_change'
        data[pct_col] = data[target_column].pct_change()
        features.append(data[pct_col].fillna(0).values)
        
        # Stack features
        feature_matrix = np.column_stack(features)
        
        # Remove NaN rows
        valid_mask = ~np.isnan(feature_matrix).any(axis=1)
        feature_matrix = feature_matrix[valid_mask]
        
        return feature_matrix
    
    def detect_isolation_forest_anomalies(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies using Isolation Forest"""
        try:
            features = self.prepare_features(data, target_column)
            
            if len(features) < 10:
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Fit and predict
            self.models['isolation_forest'].fit(features_scaled)
            predictions = self.models['isolation_forest'].predict(features_scaled)
            scores = self.models['isolation_forest'].decision_function(features_scaled)
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:  # Anomaly
                    anomalies.append({
                        'index': i,
                        'score': score,
                        'method': 'isolation_forest',
                        'severity': 'high' if score < -0.1 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Isolation Forest error: {e}")
            return []
    
    def detect_one_class_svm_anomalies(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies using One-Class SVM"""
        try:
            features = self.prepare_features(data, target_column)
            
            if len(features) < 10:
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Fit and predict
            self.models['one_class_svm'].fit(features_scaled)
            predictions = self.models['one_class_svm'].predict(features_scaled)
            scores = self.models['one_class_svm'].decision_function(features_scaled)
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:  # Anomaly
                    anomalies.append({
                        'index': i,
                        'score': score,
                        'method': 'one_class_svm',
                        'severity': 'high' if score < -0.5 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"One-Class SVM error: {e}")
            return []
    
    def detect_lof_anomalies(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies using Local Outlier Factor"""
        try:
            features = self.prepare_features(data, target_column)
            
            if len(features) < 20:  # LOF needs more data
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Fit and predict
            predictions = self.models['local_outlier_factor'].fit_predict(features_scaled)
            scores = self.models['local_outlier_factor'].negative_outlier_factor_
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:  # Anomaly
                    anomalies.append({
                        'index': i,
                        'score': score,
                        'method': 'local_outlier_factor',
                        'severity': 'high' if score < -1.5 else 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"LOF error: {e}")
            return []
    
    def detect_dbscan_anomalies(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies using DBSCAN clustering"""
        try:
            features = self.prepare_features(data, target_column)
            
            if len(features) < 10:
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Fit and predict
            labels = self.models['dbscan'].fit_predict(features_scaled)
            
            anomalies = []
            for i, label in enumerate(labels):
                if label == -1:  # Noise points are anomalies
                    anomalies.append({
                        'index': i,
                        'score': -1.0,  # DBSCAN doesn't provide scores
                        'method': 'dbscan',
                        'severity': 'medium'
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"DBSCAN error: {e}")
            return []
    
    def detect_ensemble_anomalies(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies using ensemble of multiple methods"""
        all_anomalies = []
        
        # Get anomalies from each method
        methods = ['isolation_forest', 'one_class_svm', 'lof', 'dbscan']
        
        for method in methods:
            if method == 'isolation_forest':
                anomalies = self.detect_isolation_forest_anomalies(data, target_column)
            elif method == 'one_class_svm':
                anomalies = self.detect_one_class_svm_anomalies(data, target_column)
            elif method == 'lof':
                anomalies = self.detect_lof_anomalies(data, target_column)
            elif method == 'dbscan':
                anomalies = self.detect_dbscan_anomalies(data, target_column)
            
            all_anomalies.extend(anomalies)
        
        # Ensemble voting
        ensemble_anomalies = self._ensemble_voting(all_anomalies, len(data))
        
        return ensemble_anomalies
    
    def _ensemble_voting(self, anomalies: List[Dict], data_length: int) -> List[Dict]:
        """Combine results from multiple methods using voting"""
        if not anomalies:
            return []
        
        # Count votes for each index
        vote_counts = {}
        score_sums = {}
        
        for anomaly in anomalies:
            idx = anomaly['index']
            vote_counts[idx] = vote_counts.get(idx, 0) + 1
            score_sums[idx] = score_sums.get(idx, 0) + anomaly.get('score', 0)
        
        # Determine anomalies based on voting
        ensemble_anomalies = []
        threshold = len(set(a['method'] for a in anomalies)) * 0.5  # At least half the methods
        
        for idx, votes in vote_counts.items():
            if votes >= threshold:
                avg_score = score_sums[idx] / votes
                ensemble_anomalies.append({
                    'index': idx,
                    'score': avg_score,
                    'votes': votes,
                    'method': 'ensemble',
                    'severity': 'high' if votes >= threshold * 1.5 else 'medium'
                })
        
        return ensemble_anomalies
    
    def train_supervised_anomaly_detector(self, labeled_data: pd.DataFrame, 
                                        target_column: str, label_column: str) -> Dict:
        """Train a supervised model for anomaly detection"""
        try:
            # Prepare features
            features = self.prepare_features(labeled_data, target_column)
            labels = labeled_data[label_column].values
            
            # Remove rows with NaN in features or labels
            valid_mask = ~np.isnan(features).any(axis=1) & ~np.isnan(labels)
            features = features[valid_mask]
            labels = labels[valid_mask]
            
            if len(features) < 20:
                return {'error': 'Insufficient labeled data'}
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                features, labels, test_size=0.2, random_state=42, stratify=labels
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train Random Forest
            rf_model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
            rf_model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = rf_model.predict(X_test_scaled)
            accuracy = rf_model.score(X_test_scaled, y_test)
            
            # Feature importance
            feature_names = [f'feature_{i}' for i in range(X_train_scaled.shape[1])]
            feature_importance = dict(zip(feature_names, rf_model.feature_importances_))
            
            return {
                'model': rf_model,
                'accuracy': accuracy,
                'feature_importance': feature_importance,
                'classification_report': classification_report(y_test, y_pred),
                'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_multivariate_anomalies(self, data: pd.DataFrame, 
                                    feature_columns: List[str]) -> List[Dict]:
        """Detect anomalies in multivariate data"""
        try:
            # Select features
            features_data = data[feature_columns].dropna()
            
            if len(features_data) < 10:
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features_data)
            
            # Use Isolation Forest for multivariate detection
            self.models['isolation_forest'].fit(features_scaled)
            predictions = self.models['isolation_forest'].predict(features_scaled)
            scores = self.models['isolation_forest'].decision_function(features_scaled)
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:  # Anomaly
                    original_idx = features_data.index[i]
                    anomalies.append({
                        'index': original_idx,
                        'score': score,
                        'method': 'multivariate_isolation_forest',
                        'severity': 'high' if score < -0.1 else 'medium',
                        'feature_values': features_data.iloc[i].to_dict()
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Multivariate anomaly detection error: {e}")
            return []
    
    def adaptive_contamination_detection(self, data: pd.DataFrame, target_column: str) -> List[Dict]:
        """Detect anomalies with adaptive contamination rate"""
        try:
            features = self.prepare_features(data, target_column)
            
            if len(features) < 20:
                return []
            
            # Estimate contamination rate using statistical methods
            contamination_rates = [0.05, 0.1, 0.15, 0.2]
            best_anomalies = []
            best_score = 0
            
            for contamination in contamination_rates:
                # Create model with specific contamination rate
                model = IsolationForest(contamination=contamination, random_state=42)
                features_scaled = self.scaler.fit_transform(features)
                
                model.fit(features_scaled)
                predictions = model.predict(features_scaled)
                scores = model.decision_function(features_scaled)
                
                # Evaluate quality (lower average score for anomalies = better)
                anomaly_mask = predictions == -1
                if np.sum(anomaly_mask) > 0:
                    avg_anomaly_score = np.mean(scores[anomaly_mask])
                    
                    if avg_anomaly_score < best_score or best_score == 0:
                        best_score = avg_anomaly_score
                        best_anomalies = []
                        
                        for i, (pred, score) in enumerate(zip(predictions, scores)):
                            if pred == -1:
                                best_anomalies.append({
                                    'index': i,
                                    'score': score,
                                    'method': f'adaptive_isolation_forest_{contamination}',
                                    'severity': 'high' if score < -0.1 else 'medium',
                                    'contamination_rate': contamination
                                })
            
            return best_anomalies
            
        except Exception as e:
            print(f"Adaptive contamination detection error: {e}")
            return []
    
    def calculate_anomaly_confidence(self, anomalies: List[Dict], 
                                   total_samples: int) -> List[Dict]:
        """Calculate confidence scores for detected anomalies"""
        if not anomalies:
            return []
        
        # Calculate confidence based on multiple factors
        for anomaly in anomalies:
            confidence_factors = []
            
            # Score-based confidence
            score = anomaly.get('score', 0)
            if score < 0:
                score_confidence = min(abs(score) / 0.5, 1.0)  # Normalize to 0-1
                confidence_factors.append(score_confidence)
            
            # Method-based confidence
            method = anomaly.get('method', '')
            if 'ensemble' in method:
                confidence_factors.append(0.9)
            elif 'isolation_forest' in method:
                confidence_factors.append(0.8)
            elif 'one_class_svm' in method:
                confidence_factors.append(0.7)
            else:
                confidence_factors.append(0.6)
            
            # Ensemble voting confidence
            votes = anomaly.get('votes', 1)
            max_votes = 4  # Maximum number of methods
            vote_confidence = votes / max_votes
            confidence_factors.append(vote_confidence)
            
            # Calculate overall confidence
            overall_confidence = np.mean(confidence_factors)
            anomaly['confidence'] = round(overall_confidence, 3)
        
        return anomalies
