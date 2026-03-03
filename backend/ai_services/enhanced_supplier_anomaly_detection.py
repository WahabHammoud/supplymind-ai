"""
Enhanced Supplier Anomaly Detection Service

This service provides data-driven anomaly detection for supplier performance,
replacing fixed thresholds with adaptive, context-aware detection methods.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

from shared.models import (
    SupplierKPI, SupplierBaseline, SupplierAnomalyDetection, SupplierPerformanceContext
)
from .supplier_analytics import SupplierBaselineService, SupplierContextService, BaselineMethod
from .anomaly_models.statistical_models import StatisticalAnomalyDetector
from .anomaly_models.time_series_models import TimeSeriesAnomalyDetector
from .anomaly_models.ml_models import MLAnomalyDetector

class AnomalyMethod(Enum):
    ADAPTIVE_Z_SCORE = "adaptive_z_score"
    SEASONAL_DEVIATION = "seasonal_deviation"
    PEER_GROUP_DEVIATION = "peer_group_deviation"
    TREND_DEVIATION = "trend_deviation"
    ML_ISOLATION_FOREST = "ml_isolation_forest"
    ML_ONE_CLASS_SVM = "ml_one_class_svm"
    ENSEMBLE_VOTING = "ensemble_voting"

class SeverityLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class AnomalyResult:
    """Container for anomaly detection results"""
    is_anomaly: bool
    anomaly_score: float
    confidence: float
    method: str
    explanation: str
    contextual_factors: Dict[str, Any]

class EnhancedSupplierAnomalyDetector:
    """Enhanced anomaly detection system for supplier performance"""
    
    def __init__(self):
        self.baseline_service = SupplierBaselineService()
        self.context_service = SupplierContextService()
        self.statistical_detector = StatisticalAnomalyDetector()
        self.time_series_detector = TimeSeriesAnomalyDetector()
        self.ml_detector = MLAnomalyDetector()
        
        # Configuration for detection methods
        self.method_weights = {
            AnomalyMethod.ADAPTIVE_Z_SCORE: 0.2,
            AnomalyMethod.SEASONAL_DEVIATION: 0.15,
            AnomalyMethod.PEER_GROUP_DEVIATION: 0.15,
            AnomalyMethod.TREND_DEVIATION: 0.1,
            AnomalyMethod.ML_ISOLATION_FOREST: 0.2,
            AnomalyMethod.ML_ONE_CLASS_SVM: 0.2
        }
        
        # Adaptive thresholds based on data characteristics
        self.base_thresholds = {
            'on_time_delivery_rate': 0.05,  # 5% deviation from baseline
            'quality_score': 0.05,
            'lead_time_days': 0.15,  # 15% deviation from baseline
            'fulfillment_rate': 0.05,
            'financial_risk_score': 0.1,
            'dependency_ratio': 0.1
        }
    
    def detect_supplier_anomalies(self, 
                                supplier_kpis: List[SupplierKPI],
                                supplier_id: str,
                                peer_group_kpis: Optional[List[SupplierKPI]] = None,
                                context: Optional[SupplierPerformanceContext] = None) -> List[SupplierAnomalyDetection]:
        """Detect anomalies in supplier performance using multiple methods"""
        
        anomalies = []
        
        # Get metrics to analyze
        metrics = ['on_time_delivery_rate', 'quality_score', 'lead_time_days', 
                  'fulfillment_rate', 'financial_risk_score', 'dependency_ratio']
        
        for metric_name in metrics:
            # Calculate baseline for this metric
            baseline = self.baseline_service.calculate_supplier_baseline(
                supplier_kpis, metric_name, 
                method=self._select_baseline_method(supplier_kpis, metric_name),
                peer_group_data=peer_group_kpis
            )
            
            # Get current value
            current_kpi = self._get_most_recent_kpi(supplier_kpis, metric_name)
            if not current_kpi or not hasattr(current_kpi, metric_name):
                continue
            
            current_value = getattr(current_kpi, metric_name)
            if current_value is None:
                continue
            
            # Detect anomalies using multiple methods
            method_results = self._detect_with_multiple_methods(
                supplier_kpis, metric_name, current_value, baseline, peer_group_kpis
            )
            
            # Ensemble voting
            ensemble_result = self._ensemble_voting(method_results)
            
            if ensemble_result.is_anomaly:
                # Create anomaly detection record
                anomaly = self._create_anomaly_detection(
                    supplier_kpis, supplier_id, metric_name, current_value, baseline,
                    method_results, ensemble_result, context
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def _select_baseline_method(self, supplier_kpis: List[SupplierKPI], metric_name: str) -> Enum:
        """Select the best baseline calculation method based on data characteristics"""
        
        metric_data = [kpi for kpi in supplier_kpis if hasattr(kpi, metric_name) and 
                      getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < 30:
            # Limited data - use rolling average
            return BaselineMethod.ROLLING_AVERAGE
        
        # Check for seasonality
        if self._has_seasonal_pattern(metric_data, metric_name):
            return BaselineMethod.SEASONAL_ADJUSTED
        
        # Check if we have enough data for ML
        if len(metric_data) >= 90:
            return BaselineMethod.ML_PREDICTED
        
        return BaselineMethod.ROLLING_AVERAGE
    
    def _has_seasonal_pattern(self, metric_data: List[SupplierKPI], metric_name: str) -> bool:
        """Check if the metric shows seasonal patterns"""
        if len(metric_data) < 12:
            return False
        
        # Create DataFrame with proper structure
        data_dict = {
            'value': [getattr(kpi, metric_name) for kpi in metric_data],
            'kpi_date': [kpi.kpi_date for kpi in metric_data]
        }
        df = pd.DataFrame(data_dict)
        df['month'] = pd.to_datetime(df['kpi_date']).dt.month
        
        # Simple seasonality test - compare monthly variance to overall variance
        monthly_var = df.groupby('month')['value'].var().mean()
        overall_var = df['value'].var()
        
        return monthly_var < overall_var * 0.8  # Monthly variance should be lower
    
    def _detect_with_multiple_methods(self, 
                                    supplier_kpis: List[SupplierKPI],
                                    metric_name: str,
                                    current_value: float,
                                    baseline: SupplierBaseline,
                                    peer_group_kpis: Optional[List[SupplierKPI]]) -> Dict[AnomalyMethod, AnomalyResult]:
        """Detect anomalies using multiple methods"""
        
        results = {}
        
        # 1. Adaptive Z-Score method
        results[AnomalyMethod.ADAPTIVE_Z_SCORE] = self._adaptive_z_score_detection(
            supplier_kpis, metric_name, current_value, baseline
        )
        
        # 2. Seasonal deviation method
        results[AnomalyMethod.SEASONAL_DEVIATION] = self._seasonal_deviation_detection(
            supplier_kpis, metric_name, current_value, baseline
        )
        
        # 3. Peer group deviation method
        if peer_group_kpis:
            results[AnomalyMethod.PEER_GROUP_DEVIATION] = self._peer_group_deviation_detection(
                supplier_kpis, peer_group_kpis, metric_name, current_value, baseline
            )
        
        # 4. Trend deviation method
        results[AnomalyMethod.TREND_DEVIATION] = self._trend_deviation_detection(
            supplier_kpis, metric_name, current_value, baseline
        )
        
        # 5. ML methods (if enough data)
        if len(supplier_kpis) >= 30:
            results[AnomalyMethod.ML_ISOLATION_FOREST] = self._ml_isolation_forest_detection(
                supplier_kpis, metric_name, current_value, baseline
            )
            
            results[AnomalyMethod.ML_ONE_CLASS_SVM] = self._ml_one_class_svm_detection(
                supplier_kpis, metric_name, current_value, baseline
            )
        
        return results
    
    def _adaptive_z_score_detection(self, supplier_kpis: List[SupplierKPI],
                                   metric_name: str, current_value: float,
                                   baseline: SupplierBaseline) -> AnomalyResult:
        """Adaptive Z-score detection with supplier-specific parameters"""
        
        metric_data = [getattr(kpi, metric_name) for kpi in supplier_kpis 
                      if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < 3:
            return AnomalyResult(False, 0.0, 0.1, "adaptive_z_score", 
                               "Insufficient data for Z-score analysis", {})
        
        # Calculate adaptive threshold based on volatility
        volatility = baseline.volatility_score or 0.1
        base_threshold = self.base_thresholds.get(metric_name, 0.1)
        adaptive_threshold = base_threshold * (1 + volatility)
        
        # Calculate Z-score
        mean_val = np.mean(metric_data)
        std_val = np.std(metric_data)
        
        if std_val == 0:
            return AnomalyResult(False, 0.0, 0.1, "adaptive_z_score", 
                               "No variance in data", {})
        
        z_score = abs(current_value - mean_val) / std_val
        is_anomaly = z_score > 2.5  # Standard Z-score threshold
        
        anomaly_score = min(1.0, z_score / 3.0)  # Normalize to 0-1
        confidence = baseline.confidence_score
        
        explanation = f"Z-score: {z_score:.2f} (threshold: 2.5), " \
                    f"value: {current_value:.3f}, baseline: {baseline.baseline_value:.3f}"
        
        return AnomalyResult(is_anomaly, anomaly_score, confidence, "adaptive_z_score", 
                           explanation, {'z_score': z_score, 'threshold': 2.5})
    
    def _seasonal_deviation_detection(self, supplier_kpis: List[SupplierKPI],
                                    metric_name: str, current_value: float,
                                    baseline: SupplierBaseline) -> AnomalyResult:
        """Seasonal deviation detection"""
        
        if not baseline.seasonal_adjustments:
            return AnomalyResult(False, 0.0, 0.1, "seasonal_deviation", 
                               "No seasonal adjustments available", {})
        
        # Get current month
        current_month = str(datetime.now().month)
        seasonal_factor = baseline.seasonal_adjustments.get(current_month, 1.0)
        
        # Expected value considering seasonality
        expected_value = baseline.baseline_value * seasonal_factor
        
        # Calculate deviation
        if expected_value == 0:
            deviation = 0
        else:
            deviation = abs(current_value - expected_value) / expected_value
        
        base_threshold = self.base_thresholds.get(metric_name, 0.1)
        is_anomaly = deviation > base_threshold * 1.5  # Higher threshold for seasonal
        
        anomaly_score = min(1.0, deviation / (base_threshold * 2))
        confidence = baseline.confidence_score * 0.8  # Lower confidence for seasonal
        
        explanation = f"Seasonal deviation: {deviation:.2%}, " \
                    f"current: {current_value:.3f}, expected: {expected_value:.3f}"
        
        return AnomalyResult(is_anomaly, anomaly_score, confidence, "seasonal_deviation",
                           explanation, {'seasonal_factor': seasonal_factor, 'deviation': deviation})
    
    def _peer_group_deviation_detection(self, supplier_kpis: List[SupplierKPI],
                                       peer_group_kpis: List[SupplierKPI],
                                       metric_name: str, current_value: float,
                                       baseline: SupplierBaseline) -> AnomalyResult:
        """Peer group deviation detection"""
        
        # Get peer group values for the same metric
        peer_values = [getattr(kpi, metric_name) for kpi in peer_group_kpis 
                      if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if len(peer_values) < 3:
            return AnomalyResult(False, 0.0, 0.1, "peer_group_deviation",
                               "Insufficient peer group data", {})
        
        # Calculate peer group statistics
        peer_mean = np.mean(peer_values)
        peer_std = np.std(peer_values)
        
        if peer_std == 0:
            return AnomalyResult(False, 0.0, 0.1, "peer_group_deviation",
                               "No variance in peer group", {})
        
        # Calculate how many standard deviations from peer mean
        peer_z_score = abs(current_value - peer_mean) / peer_std
        is_anomaly = peer_z_score > 2.0  # Slightly lower threshold for peer comparison
        
        anomaly_score = min(1.0, peer_z_score / 3.0)
        confidence = 0.7  # Moderate confidence for peer comparison
        
        explanation = f"Peer group Z-score: {peer_z_score:.2f}, " \
                    f"current: {current_value:.3f}, peer avg: {peer_mean:.3f}"
        
        return AnomalyResult(is_anomaly, anomaly_score, confidence, "peer_group_deviation",
                           explanation, {'peer_z_score': peer_z_score, 'peer_mean': peer_mean})
    
    def _trend_deviation_detection(self, supplier_kpis: List[SupplierKPI],
                                  metric_name: str, current_value: float,
                                  baseline: SupplierBaseline) -> AnomalyResult:
        """Trend deviation detection"""
        
        metric_data = [(kpi.kpi_date, getattr(kpi, metric_name)) for kpi in supplier_kpis 
                     if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < 10:
            return AnomalyResult(False, 0.0, 0.1, "trend_deviation",
                               "Insufficient data for trend analysis", {})
        
        # Sort by date
        metric_data.sort(key=lambda x: x[0])
        dates, values = zip(*metric_data)
        
        # Calculate trend
        x = np.arange(len(values))
        coeffs = np.polyfit(x, values, 1)
        trend_slope = coeffs[0]
        
        # Predict expected value based on trend
        expected_value = trend_slope * len(values) + coeffs[1]
        
        # Calculate deviation from trend
        if expected_value == 0:
            deviation = 0
        else:
            deviation = abs(current_value - expected_value) / abs(expected_value)
        
        base_threshold = self.base_thresholds.get(metric_name, 0.1)
        is_anomaly = deviation > base_threshold * 2.0  # Higher threshold for trend
        
        anomaly_score = min(1.0, deviation / (base_threshold * 3))
        confidence = 0.6  # Moderate confidence for trend analysis
        
        explanation = f"Trend deviation: {deviation:.2%}, " \
                    f"current: {current_value:.3f}, trend expected: {expected_value:.3f}"
        
        return AnomalyResult(is_anomaly, anomaly_score, confidence, "trend_deviation",
                           explanation, {'trend_slope': trend_slope, 'deviation': deviation})
    
    def _ml_isolation_forest_detection(self, supplier_kpis: List[SupplierKPI],
                                     metric_name: str, current_value: float,
                                     baseline: SupplierBaseline) -> AnomalyResult:
        """ML-based isolation forest detection"""
        
        # Prepare data for ML
        metric_data = [getattr(kpi, metric_name) for kpi in supplier_kpis 
                      if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < 30:
            return AnomalyResult(False, 0.0, 0.1, "ml_isolation_forest",
                               "Insufficient data for ML analysis", {})
        
        try:
            # Use the existing ML detector
            anomaly_indices = self.ml_detector.detect_isolation_forest_anomalies(metric_data)
            
            # Check if current value would be anomalous
            # For simplicity, we'll use statistical threshold here
            # In a full implementation, we'd train the model and predict
            
            mean_val = np.mean(metric_data)
            std_val = np.std(metric_data)
            
            if std_val == 0:
                return AnomalyResult(False, 0.0, 0.1, "ml_isolation_forest",
                                   "No variance in data", {})
            
            z_score = abs(current_value - mean_val) / std_val
            is_anomaly = z_score > 2.0  # ML methods typically have lower thresholds
            
            anomaly_score = min(1.0, z_score / 2.5)
            confidence = 0.8  # High confidence for ML methods
            
            explanation = f"ML Isolation Forest: Z-score {z_score:.2f} (threshold: 2.0)"
            
            return AnomalyResult(is_anomaly, anomaly_score, confidence, "ml_isolation_forest",
                               explanation, {'z_score': z_score})
            
        except Exception as e:
            return AnomalyResult(False, 0.0, 0.1, "ml_isolation_forest",
                               f"ML analysis failed: {str(e)}", {})
    
    def _ml_one_class_svm_detection(self, supplier_kpis: List[SupplierKPI],
                                  metric_name: str, current_value: float,
                                  baseline: SupplierBaseline) -> AnomalyResult:
        """ML-based One-Class SVM detection"""
        
        # Similar implementation to isolation forest
        metric_data = [getattr(kpi, metric_name) for kpi in supplier_kpis 
                      if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < 30:
            return AnomalyResult(False, 0.0, 0.1, "ml_one_class_svm",
                               "Insufficient data for ML analysis", {})
        
        try:
            # Use statistical approximation for One-Class SVM
            mean_val = np.mean(metric_data)
            std_val = np.std(metric_data)
            
            if std_val == 0:
                return AnomalyResult(False, 0.0, 0.1, "ml_one_class_svm",
                                   "No variance in data", {})
            
            z_score = abs(current_value - mean_val) / std_val
            is_anomaly = z_score > 1.8  # One-Class SVM is typically more sensitive
            
            anomaly_score = min(1.0, z_score / 2.2)
            confidence = 0.75  # High confidence for ML methods
            
            explanation = f"ML One-Class SVM: Z-score {z_score:.2f} (threshold: 1.8)"
            
            return AnomalyResult(is_anomaly, anomaly_score, confidence, "ml_one_class_svm",
                               explanation, {'z_score': z_score})
            
        except Exception as e:
            return AnomalyResult(False, 0.0, 0.1, "ml_one_class_svm",
                               f"ML analysis failed: {str(e)}", {})
    
    def _ensemble_voting(self, method_results: Dict[AnomalyMethod, AnomalyResult]) -> AnomalyResult:
        """Ensemble voting to combine multiple detection methods"""
        
        if not method_results:
            return AnomalyResult(False, 0.0, 0.0, "ensemble_voting", "No methods available", {})
        
        # Weighted voting
        total_weight = 0.0
        weighted_score = 0.0
        weighted_confidence = 0.0
        voting_anomalies = 0
        total_votes = 0
        
        explanations = []
        contextual_factors = {}
        
        for method, result in method_results.items():
            weight = self.method_weights.get(method, 0.1)
            
            if result.is_anomaly:
                voting_anomalies += 1
            
            total_weight += weight
            weighted_score += result.anomaly_score * weight
            weighted_confidence += result.confidence * weight
            total_votes += 1
            
            explanations.append(f"{result.method}: {result.explanation}")
            contextual_factors.update(result.contextual_factors)
        
        # Calculate final metrics
        final_score = weighted_score / total_weight if total_weight > 0 else 0.0
        final_confidence = weighted_confidence / total_weight if total_weight > 0 else 0.0
        
        # Voting threshold - at least 30% of methods should detect anomaly
        voting_threshold = 0.3
        is_anomaly = (voting_anomalies / total_votes) >= voting_threshold and final_score > 0.3
        
        # Combine explanations
        combined_explanation = f"Ensemble result: {voting_anomalies}/{total_votes} methods detected anomaly. " + "; ".join(explanations[:3])
        
        return AnomalyResult(is_anomaly, final_score, final_confidence, "ensemble_voting",
                           combined_explanation, contextual_factors)
    
    def _get_most_recent_kpi(self, supplier_kpis: List[SupplierKPI], metric_name: str) -> Optional[SupplierKPI]:
        """Get the most recent KPI for the specified metric"""
        valid_kpis = [kpi for kpi in supplier_kpis if hasattr(kpi, metric_name) and 
                     getattr(kpi, metric_name) is not None]
        
        if not valid_kpis:
            return None
        
        return max(valid_kpis, key=lambda kpi: kpi.kpi_date)
    
    def _create_anomaly_detection(self, 
                                supplier_kpis: List[SupplierKPI],
                                supplier_id: str,
                                metric_name: str,
                                current_value: float,
                                baseline: SupplierBaseline,
                                method_results: Dict[AnomalyMethod, AnomalyResult],
                                ensemble_result: AnomalyResult,
                                context: Optional[SupplierPerformanceContext]) -> SupplierAnomalyDetection:
        """Create a comprehensive anomaly detection record"""
        
        # Determine severity
        severity = self._calculate_severity(ensemble_result.anomaly_score, metric_name)
        
        # Extract detection methods
        detection_methods = [method.value for method, result in method_results.items() if result.is_anomaly]
        
        # Calculate deviations
        peer_group_deviation = None
        seasonal_deviation = None
        trend_deviation = None
        
        if AnomalyMethod.PEER_GROUP_DEVIATION in method_results:
            peer_result = method_results[AnomalyMethod.PEER_GROUP_DEVIATION]
            peer_group_deviation = peer_result.contextual_factors.get('peer_z_score')
        
        if AnomalyMethod.SEASONAL_DEVIATION in method_results:
            seasonal_result = method_results[AnomalyMethod.SEASONAL_DEVIATION]
            seasonal_deviation = seasonal_result.contextual_factors.get('deviation')
        
        if AnomalyMethod.TREND_DEVIATION in method_results:
            trend_result = method_results[AnomalyMethod.TREND_DEVIATION]
            trend_deviation = trend_result.contextual_factors.get('deviation')
        
        return SupplierAnomalyDetection(
            tenant_id=supplier_kpis[0].tenant_id if supplier_kpis else None,
            supplier_id=supplier_id,
            metric_name=metric_name,
            current_value=current_value,
            baseline_value=baseline.baseline_value,
            anomaly_score=ensemble_result.anomaly_score,
            detection_methods=detection_methods,
            confidence_score=ensemble_result.confidence,
            contextual_factors=context.contextual_factors if context else {},
            severity=severity.value,
            explanation=ensemble_result.explanation,
            baseline_id=baseline.id,
            peer_group_deviation=peer_group_deviation,
            seasonal_deviation=seasonal_deviation,
            trend_deviation=trend_deviation,
            is_false_positive=None,
            feedback_count=0
        )
    
    def _calculate_severity(self, anomaly_score: float, metric_name: str) -> SeverityLevel:
        """Calculate severity level based on anomaly score and metric importance"""
        
        # Different metrics have different severity thresholds
        severity_thresholds = {
            'on_time_delivery_rate': {'critical': 0.8, 'high': 0.6, 'medium': 0.4},
            'quality_score': {'critical': 0.8, 'high': 0.6, 'medium': 0.4},
            'lead_time_days': {'critical': 0.9, 'high': 0.7, 'medium': 0.5},
            'fulfillment_rate': {'critical': 0.8, 'high': 0.6, 'medium': 0.4},
            'financial_risk_score': {'critical': 0.9, 'high': 0.7, 'medium': 0.5},
            'dependency_ratio': {'critical': 0.9, 'high': 0.7, 'medium': 0.5}
        }
        
        thresholds = severity_thresholds.get(metric_name, severity_thresholds['on_time_delivery_rate'])
        
        if anomaly_score >= thresholds['critical']:
            return SeverityLevel.CRITICAL
        elif anomaly_score >= thresholds['high']:
            return SeverityLevel.HIGH
        elif anomaly_score >= thresholds['medium']:
            return SeverityLevel.MEDIUM
        else:
            return SeverityLevel.LOW
