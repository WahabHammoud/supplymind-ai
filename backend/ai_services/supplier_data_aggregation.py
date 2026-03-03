"""
Supplier Data Aggregation Service

This service provides historical data aggregation and processing for supplier analytics,
including data cleaning, validation, and preparation for anomaly detection.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

from shared.models import SupplierKPI, Supplier, SupplierBaseline

class DataQualityLevel(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"

@dataclass
class AggregationResult:
    """Container for data aggregation results"""
    supplier_kpis: List[SupplierKPI]
    data_quality: DataQualityLevel
    completeness_score: float
    consistency_score: float
    timeliness_score: float
    aggregated_metrics: Dict[str, Any]
    data_gaps: List[Dict[str, Any]]

class SupplierDataAggregator:
    """Service for aggregating and processing supplier data"""
    
    def __init__(self):
        self.default_lookback_days = 365
        self.min_data_points = 10
        self.quality_thresholds = {
            'completeness': {'high': 0.9, 'medium': 0.7, 'low': 0.5},
            'consistency': {'high': 0.85, 'medium': 0.7, 'low': 0.5},
            'timeliness': {'high': 0.95, 'medium': 0.8, 'low': 0.6}
        }
    
    def aggregate_supplier_data(self, 
                              raw_supplier_data: List[Dict],
                              supplier_id: str,
                              lookback_days: int = None) -> AggregationResult:
        """Aggregate and process raw supplier data into structured KPIs"""
        
        lookback_days = lookback_days or self.default_lookback_days
        cutoff_date = datetime.now() - timedelta(days=lookback_days)
        
        # Filter data by date
        filtered_data = self._filter_data_by_date(raw_supplier_data, cutoff_date)
        
        # Clean and validate data
        cleaned_data = self._clean_supplier_data(filtered_data)
        
        # Calculate data quality metrics
        quality_metrics = self._calculate_data_quality(cleaned_data)
        
        # Aggregate into KPIs
        supplier_kpis = self._aggregate_to_kpis(cleaned_data, supplier_id)
        
        # Identify data gaps
        data_gaps = self._identify_data_gaps(supplier_kpis, lookback_days)
        
        # Calculate aggregated metrics
        aggregated_metrics = self._calculate_aggregated_metrics(supplier_kpis)
        
        return AggregationResult(
            supplier_kpis=supplier_kpis,
            data_quality=quality_metrics['overall_quality'],
            completeness_score=quality_metrics['completeness'],
            consistency_score=quality_metrics['consistency'],
            timeliness_score=quality_metrics['timeliness'],
            aggregated_metrics=aggregated_metrics,
            data_gaps=data_gaps
        )
    
    def _filter_data_by_date(self, data: List[Dict], cutoff_date: datetime) -> List[Dict]:
        """Filter data to include only records within the lookback period"""
        filtered_data = []
        
        for record in data:
            record_date = self._parse_date(record.get('date', record.get('kpi_date', record.get('created_at'))))
            if record_date and record_date >= cutoff_date:
                filtered_data.append(record)
        
        return filtered_data
    
    def _clean_supplier_data(self, data: List[Dict]) -> List[Dict]:
        """Clean and standardize supplier data"""
        cleaned_data = []
        
        for record in data:
            cleaned_record = record.copy()
            
            # Standardize metric names
            cleaned_record = self._standardize_metric_names(cleaned_record)
            
            # Validate and clean numeric values
            cleaned_record = self._clean_numeric_values(cleaned_record)
            
            # Handle missing values
            cleaned_record = self._handle_missing_values(cleaned_record)
            
            # Validate business logic
            if self._validate_record_logic(cleaned_record):
                cleaned_data.append(cleaned_record)
        
        return cleaned_data
    
    def _standardize_metric_names(self, record: Dict) -> Dict:
        """Standardize metric names across different data sources"""
        name_mapping = {
            'on_time_delivery': 'on_time_delivery_rate',
            'delivery_rate': 'on_time_delivery_rate',
            'ontime_delivery_rate': 'on_time_delivery_rate',
            'quality_rating': 'quality_score',
            'rating': 'quality_score',
            'defect_rate': 'defect_rate',
            'lead_time': 'lead_time_days',
            'avg_lead_time': 'lead_time_days',
            'fulfillment': 'fulfillment_rate',
            'order_fulfillment_rate': 'fulfillment_rate',
            'backlog': 'backlog_orders',
            'order_backlog': 'backlog_orders'
        }
        
        for old_name, new_name in name_mapping.items():
            if old_name in record and new_name not in record:
                record[new_name] = record[old_name]
        
        return record
    
    def _clean_numeric_values(self, record: Dict) -> Dict:
        """Clean and validate numeric values"""
        numeric_fields = [
            'on_time_delivery_rate', 'quality_score', 'defect_rate', 
            'lead_time_days', 'fulfillment_rate', 'backlog_orders',
            'total_orders', 'on_time_orders', 'total_value',
            'financial_risk_score', 'dependency_ratio'
        ]
        
        for field in numeric_fields:
            if field in record:
                value = record[field]
                if value is None:
                    continue
                
                # Convert to float if possible
                try:
                    numeric_value = float(value)
                    
                    # Apply business logic validation
                    if field in ['on_time_delivery_rate', 'quality_score', 'fulfillment_rate']:
                        # These should be between 0 and 1
                        numeric_value = max(0.0, min(1.0, numeric_value))
                    elif field == 'defect_rate':
                        # Defect rate should be between 0 and 1
                        numeric_value = max(0.0, min(1.0, numeric_value))
                    elif field in ['lead_time_days', 'backlog_orders', 'total_orders', 'on_time_orders']:
                        # These should be non-negative
                        numeric_value = max(0.0, numeric_value)
                    elif field == 'financial_risk_score':
                        # Risk score should be between 0 and 100
                        numeric_value = max(0.0, min(100.0, numeric_value))
                    elif field == 'dependency_ratio':
                        # Dependency ratio should be between 0 and 1
                        numeric_value = max(0.0, min(1.0, numeric_value))
                    
                    record[field] = numeric_value
                    
                except (ValueError, TypeError):
                    # If conversion fails, set to None
                    record[field] = None
        
        return record
    
    def _handle_missing_values(self, record: Dict) -> Dict:
        """Handle missing values through imputation or flagging"""
        # For rate metrics, if missing but we have component data, calculate
        if 'on_time_delivery_rate' not in record or record['on_time_delivery_rate'] is None:
            if 'total_orders' in record and 'on_time_orders' in record:
                total_orders = record.get('total_orders', 0)
                on_time_orders = record.get('on_time_orders', 0)
                if total_orders > 0:
                    record['on_time_delivery_rate'] = on_time_orders / total_orders
                    record['calculation_method'] = 'derived'
        
        # For quality score, if missing but we have defect rate, calculate
        if 'quality_score' not in record or record['quality_score'] is None:
            if 'defect_rate' in record and record['defect_rate'] is not None:
                defect_rate = record['defect_rate']
                record['quality_score'] = max(0.0, 1.0 - defect_rate)
                record['calculation_method'] = 'derived'
        
        return record
    
    def _validate_record_logic(self, record: Dict) -> bool:
        """Validate business logic for the record"""
        # Check for required fields
        if not record.get('supplier_id') and not record.get('id'):
            return False
        
        # Check for at least one metric
        metric_fields = [
            'on_time_delivery_rate', 'quality_score', 'lead_time_days',
            'fulfillment_rate', 'backlog_orders', 'financial_risk_score'
        ]
        
        has_metric = any(field in record and record[field] is not None for field in metric_fields)
        if not has_metric:
            return False
        
        # Validate logical consistency
        if 'total_orders' in record and 'on_time_orders' in record:
            total_orders = record.get('total_orders', 0)
            on_time_orders = record.get('on_time_orders', 0)
            if total_orders > 0 and on_time_orders > total_orders:
                return False  # On-time orders can't exceed total orders
        
        return True
    
    def _calculate_data_quality(self, data: List[Dict]) -> Dict[str, Any]:
        """Calculate data quality metrics"""
        if not data:
            return {
                'completeness': 0.0,
                'consistency': 0.0,
                'timeliness': 0.0,
                'overall_quality': DataQualityLevel.INSUFFICIENT
            }
        
        # Completeness: percentage of non-null values
        total_fields = 0
        non_null_fields = 0
        
        metric_fields = [
            'on_time_delivery_rate', 'quality_score', 'lead_time_days',
            'fulfillment_rate', 'backlog_orders', 'financial_risk_score',
            'total_orders', 'on_time_orders', 'total_value'
        ]
        
        for record in data:
            for field in metric_fields:
                total_fields += 1
                if field in record and record[field] is not None:
                    non_null_fields += 1
        
        completeness = non_null_fields / total_fields if total_fields > 0 else 0.0
        
        # Consistency: check for outliers and logical inconsistencies
        consistency = self._calculate_consistency_score(data)
        
        # Timeliness: how recent is the data
        timeliness = self._calculate_timeliness_score(data)
        
        # Overall quality assessment
        overall_quality = self._assess_overall_quality(completeness, consistency, timeliness)
        
        return {
            'completeness': completeness,
            'consistency': consistency,
            'timeliness': timeliness,
            'overall_quality': overall_quality
        }
    
    def _calculate_consistency_score(self, data: List[Dict]) -> float:
        """Calculate consistency score based on outlier detection and logical consistency"""
        if len(data) < 3:
            return 0.5  # Can't assess consistency with limited data
        
        consistency_score = 1.0
        metric_fields = ['on_time_delivery_rate', 'quality_score', 'lead_time_days']
        
        for field in metric_fields:
            values = [record.get(field) for record in data if record.get(field) is not None]
            
            if len(values) < 3:
                continue
            
            # Check for outliers using IQR method
            values_array = np.array(values)
            Q1 = np.percentile(values_array, 25)
            Q3 = np.percentile(values_array, 75)
            IQR = Q3 - Q1
            
            if IQR > 0:
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = np.sum((values_array < lower_bound) | (values_array > upper_bound))
                outlier_ratio = outliers / len(values)
                
                # Reduce consistency score based on outlier ratio
                consistency_score -= outlier_ratio * 0.3
        
        return max(0.0, consistency_score)
    
    def _calculate_timeliness_score(self, data: List[Dict]) -> float:
        """Calculate timeliness score based on data recency"""
        if not data:
            return 0.0
        
        # Get the most recent date
        dates = []
        for record in data:
            date = self._parse_date(record.get('date', record.get('kpi_date', record.get('created_at'))))
            if date:
                dates.append(date)
        
        if not dates:
            return 0.0
        
        most_recent = max(dates)
        days_since_latest = (datetime.now() - most_recent).days
        
        # Calculate timeliness score
        if days_since_latest <= 1:
            return 1.0
        elif days_since_latest <= 7:
            return 0.9
        elif days_since_latest <= 30:
            return 0.7
        elif days_since_latest <= 90:
            return 0.5
        else:
            return 0.3
    
    def _assess_overall_quality(self, completeness: float, consistency: float, timeliness: float) -> DataQualityLevel:
        """Assess overall data quality"""
        thresholds = self.quality_thresholds
        
        # Check if any dimension is insufficient
        if completeness < thresholds['completeness']['low']:
            return DataQualityLevel.INSUFFICIENT
        if consistency < thresholds['consistency']['low']:
            return DataQualityLevel.INSUFFICIENT
        if timeliness < thresholds['timeliness']['low']:
            return DataQualityLevel.INSUFFICIENT
        
        # Determine overall quality level
        high_count = sum([
            completeness >= thresholds['completeness']['high'],
            consistency >= thresholds['consistency']['high'],
            timeliness >= thresholds['timeliness']['high']
        ])
        
        medium_count = sum([
            completeness >= thresholds['completeness']['medium'],
            consistency >= thresholds['consistency']['medium'],
            timeliness >= thresholds['timeliness']['medium']
        ])
        
        if high_count >= 2:
            return DataQualityLevel.HIGH
        elif medium_count >= 2:
            return DataQualityLevel.MEDIUM
        else:
            return DataQualityLevel.LOW
    
    def _aggregate_to_kpis(self, data: List[Dict], supplier_id: str) -> List[SupplierKPI]:
        """Aggregate cleaned data into SupplierKPI objects"""
        # Group data by date
        daily_data = {}
        
        for record in data:
            date = self._parse_date(record.get('date', record.get('kpi_date')))
            if not date:
                continue
            
            date_str = date.strftime('%Y-%m-%d')
            if date_str not in daily_data:
                daily_data[date_str] = {
                    'supplier_id': supplier_id,
                    'kpi_date': date,
                    'records': []
                }
            
            daily_data[date_str]['records'].append(record)
        
        # Create SupplierKPI objects
        supplier_kpis = []
        
        for date_str, day_data in daily_data.items():
            kpi_data = self._aggregate_daily_kpis(day_data['records'])
            kpi_data.update({
                'supplier_id': supplier_id,
                'kpi_date': day_data['kpi_date']
            })
            
            # Create SupplierKPI object
            supplier_kpi = SupplierKPI(**kpi_data)
            supplier_kpis.append(supplier_kpi)
        
        # Sort by date
        supplier_kpis.sort(key=lambda kpi: kpi.kpi_date)
        
        return supplier_kpis
    
    def _aggregate_daily_kpis(self, daily_records: List[Dict]) -> Dict[str, Any]:
        """Aggregate multiple records for a single day into KPI values"""
        aggregated = {}
        
        # Numeric aggregation
        numeric_fields = [
            'on_time_delivery_rate', 'quality_score', 'defect_rate',
            'lead_time_days', 'fulfillment_rate', 'backlog_orders',
            'total_orders', 'on_time_orders', 'total_value',
            'financial_risk_score', 'dependency_ratio'
        ]
        
        for field in numeric_fields:
            values = [record.get(field) for record in daily_records if record.get(field) is not None]
            
            if values:
                if field in ['total_orders', 'on_time_orders', 'backlog_orders', 'total_value']:
                    # Sum these fields
                    aggregated[field] = sum(values)
                else:
                    # Average these fields
                    aggregated[field] = np.mean(values)
            else:
                aggregated[field] = None
        
        # Calculate derived metrics if needed
        if aggregated.get('total_orders', 0) > 0 and aggregated.get('on_time_orders', 0) > 0:
            if not aggregated.get('on_time_delivery_rate'):
                aggregated['on_time_delivery_rate'] = aggregated['on_time_orders'] / aggregated['total_orders']
        
        # Data quality metrics
        aggregated['data_completeness'] = self._calculate_daily_completeness(daily_records)
        aggregated['calculation_method'] = 'aggregated'
        aggregated['confidence_score'] = self._calculate_daily_confidence(daily_records)
        
        return aggregated
    
    def _calculate_daily_completeness(self, records: List[Dict]) -> float:
        """Calculate completeness score for daily data"""
        if not records:
            return 0.0
        
        total_fields = 0
        non_null_fields = 0
        
        metric_fields = [
            'on_time_delivery_rate', 'quality_score', 'lead_time_days',
            'fulfillment_rate', 'backlog_orders', 'financial_risk_score'
        ]
        
        for record in records:
            for field in metric_fields:
                total_fields += 1
                if field in record and record[field] is not None:
                    non_null_fields += 1
        
        return non_null_fields / total_fields if total_fields > 0 else 0.0
    
    def _calculate_daily_confidence(self, records: List[Dict]) -> float:
        """Calculate confidence score for daily data"""
        completeness = self._calculate_daily_completeness(records)
        
        # Base confidence on completeness
        confidence = completeness
        
        # Adjust based on number of records (more records = higher confidence)
        record_count = len(records)
        if record_count >= 5:
            confidence *= 1.0
        elif record_count >= 3:
            confidence *= 0.9
        elif record_count >= 1:
            confidence *= 0.7
        else:
            confidence = 0.3
        
        return min(1.0, confidence)
    
    def _identify_data_gaps(self, supplier_kpis: List[SupplierKPI], lookback_days: int) -> List[Dict[str, Any]]:
        """Identify gaps in the data timeline"""
        if not supplier_kpis:
            return [{'type': 'no_data', 'period': f'Last {lookback_days} days', 'severity': 'critical'}]
        
        gaps = []
        dates = [kpi.kpi_date.date() for kpi in supplier_kpis]
        
        # Sort dates
        dates.sort()
        
        # Check for missing days
        expected_dates = set()
        start_date = datetime.now().date() - timedelta(days=lookback_days)
        end_date = datetime.now().date()
        
        current_date = start_date
        while current_date <= end_date:
            expected_dates.add(current_date)
            current_date += timedelta(days=1)
        
        missing_dates = expected_dates - set(dates)
        
        if missing_dates:
            # Group consecutive missing dates
            missing_sorted = sorted(missing_dates)
            gap_start = missing_sorted[0]
            gap_end = missing_sorted[0]
            
            for date in missing_sorted[1:]:
                if date == gap_end + timedelta(days=1):
                    gap_end = date
                else:
                    # Record the gap
                    gap_length = (gap_end - gap_start).days + 1
                    severity = 'critical' if gap_length > 30 else 'high' if gap_length > 7 else 'medium'
                    
                    gaps.append({
                        'type': 'missing_data',
                        'start_date': gap_start.strftime('%Y-%m-%d'),
                        'end_date': gap_end.strftime('%Y-%m-%d'),
                        'days_missing': gap_length,
                        'severity': severity
                    })
                    
                    gap_start = gap_end = date
            
            # Don't forget the last gap
            if gap_start in missing_dates:
                gap_length = (gap_end - gap_start).days + 1
                severity = 'critical' if gap_length > 30 else 'high' if gap_length > 7 else 'medium'
                
                gaps.append({
                    'type': 'missing_data',
                    'start_date': gap_start.strftime('%Y-%m-%d'),
                    'end_date': gap_end.strftime('%Y-%m-%d'),
                    'days_missing': gap_length,
                    'severity': severity
                })
        
        return gaps
    
    def _calculate_aggregated_metrics(self, supplier_kpis: List[SupplierKPI]) -> Dict[str, Any]:
        """Calculate aggregated metrics across all KPIs"""
        if not supplier_kpis:
            return {}
        
        metrics = {}
        
        # Basic statistics
        metrics['total_records'] = len(supplier_kpis)
        metrics['date_range'] = {
            'start': min(kpi.kpi_date for kpi in supplier_kpis).strftime('%Y-%m-%d'),
            'end': max(kpi.kpi_date for kpi in supplier_kpis).strftime('%Y-%m-%d')
        }
        
        # Metric-specific aggregations
        metric_fields = [
            'on_time_delivery_rate', 'quality_score', 'lead_time_days',
            'fulfillment_rate', 'backlog_orders', 'financial_risk_score'
        ]
        
        for field in metric_fields:
            values = [getattr(kpi, field) for kpi in supplier_kpis if getattr(kpi, field) is not None]
            
            if values:
                metrics[field] = {
                    'mean': np.mean(values),
                    'median': np.median(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values),
                    'latest': values[-1],  # Most recent value
                    'trend': self._calculate_trend(values)
                }
        
        return metrics
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction for a series of values"""
        if len(values) < 3:
            return 'insufficient_data'
        
        # Simple linear trend
        x = np.arange(len(values))
        coeffs = np.polyfit(x, values, 1)
        slope = coeffs[0]
        
        mean_val = np.mean(values)
        if mean_val == 0:
            return 'stable'
        
        relative_slope = slope / mean_val
        
        if relative_slope > 0.02:
            return 'improving'
        elif relative_slope < -0.02:
            return 'declining'
        else:
            return 'stable'
    
    def _parse_date(self, date_value: Any) -> Optional[datetime]:
        """Parse date from various formats"""
        if not date_value:
            return None
        
        if isinstance(date_value, datetime):
            return date_value
        
        if isinstance(date_value, str):
            try:
                # Try common date formats
                for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%SZ']:
                    try:
                        return datetime.strptime(date_value, fmt)
                    except ValueError:
                        continue
                
                # Try ISO format parsing
                return datetime.fromisoformat(date_value.replace('Z', '+00:00'))
                
            except ValueError:
                return None
        
        return None
