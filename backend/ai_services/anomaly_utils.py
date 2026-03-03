import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
import json

class AnomalyUtils:
    """Utility functions for anomaly detection and processing"""
    
    @staticmethod
    def convert_numpy_types(obj):
        """Convert numpy types to native Python types for JSON serialization"""
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {key: AnomalyUtils.convert_numpy_types(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [AnomalyUtils.convert_numpy_types(item) for item in obj]
        else:
            return obj
    
    @staticmethod
    def normalize_anomaly_data(anomalies: List[Dict]) -> List[Dict]:
        """Normalize anomaly data to consistent format"""
        normalized = []
        
        for anomaly in anomalies:
            # Convert numpy types to native Python types
            anomaly = AnomalyUtils.convert_numpy_types(anomaly)
            entity_id = (
                anomaly.get('supplier_id')
                or anomaly.get('item_id')
                or anomaly.get('product_id')
                or anomaly.get('shipment_id')
                or anomaly.get('entity_id')
            )
            entity_type = (
                anomaly.get('entity_type')
                or ('supplier' if anomaly.get('supplier_id') else None)
                or ('item' if anomaly.get('item_id') else None)
                or ('product' if anomaly.get('product_id') else None)
                or ('shipment' if anomaly.get('shipment_id') else None)
            )
            
            normalized_anomaly = {
                'id': anomaly.get('id', f"anomaly_{len(normalized)}"),
                'type': anomaly.get('type', 'unknown'),
                'severity': anomaly.get('severity', 'medium'),
                'confidence': anomaly.get('confidence', 0.5),
                'date': anomaly.get('date', datetime.now().strftime('%Y-%m-%d')),
                'description': anomaly.get('description', 'Anomaly detected'),
                'value': anomaly.get('value'),
                'threshold': anomaly.get('threshold'),
                'method': anomaly.get('method', 'unknown'),
                'entity_id': entity_id,
                'entity_type': entity_type,
                'metadata': {
                    'item_id': anomaly.get('item_id'),
                    'supplier_id': anomaly.get('supplier_id'),
                    'supplier_name': anomaly.get('supplier_name'),
                    'item_name': anomaly.get('item_name'),
                    'entity_id': entity_id,
                    'entity_type': entity_type,
                    'shipment_id': anomaly.get('shipment_id'),
                    'score': anomaly.get('score'),
                    'index': anomaly.get('index'),
                    'metric': anomaly.get('metric'),
                }
            }
            
            # Remove None values from metadata
            normalized_anomaly['metadata'] = {
                k: v for k, v in normalized_anomaly['metadata'].items() 
                if v is not None
            }
            
            normalized.append(normalized_anomaly)
        
        return normalized
    
    @staticmethod
    def filter_anomalies_by_severity(anomalies: List[Dict], 
                                   min_severity: str = 'medium') -> List[Dict]:
        """Filter anomalies by minimum severity level"""
        severity_order = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}
        min_level = severity_order.get(min_severity, 2)
        
        filtered = []
        for anomaly in anomalies:
            severity = anomaly.get('severity', 'medium')
            if severity_order.get(severity, 2) >= min_level:
                filtered.append(anomaly)
        
        return filtered
    
    @staticmethod
    def filter_anomalies_by_date(anomalies: List[Dict], 
                               start_date: str = None, 
                               end_date: str = None) -> List[Dict]:
        """Filter anomalies by date range"""
        if not start_date and not end_date:
            return anomalies
        
        filtered = []
        for anomaly in anomalies:
            anomaly_date = anomaly.get('date')
            if not anomaly_date:
                continue
            
            try:
                anomaly_dt = pd.to_datetime(anomaly_date)
                
                # Check start date
                if start_date:
                    start_dt = pd.to_datetime(start_date)
                    if anomaly_dt < start_dt:
                        continue
                
                # Check end date
                if end_date:
                    end_dt = pd.to_datetime(end_date)
                    if anomaly_dt > end_dt:
                        continue
                
                filtered.append(anomaly)
                
            except Exception:
                continue
        
        return filtered
    
    @staticmethod
    def group_anomalies_by_type(anomalies: List[Dict]) -> Dict[str, List[Dict]]:
        """Group anomalies by type"""
        grouped = {}
        
        for anomaly in anomalies:
            anomaly_type = anomaly.get('type', 'unknown')
            if anomaly_type not in grouped:
                grouped[anomaly_type] = []
            grouped[anomaly_type].append(anomaly)
        
        return grouped
    
    @staticmethod
    def calculate_anomaly_statistics(anomalies: List[Dict]) -> Dict:
        """Calculate comprehensive statistics for anomalies"""
        if not anomalies:
            return {
                'total_count': 0,
                'by_severity': {},
                'by_type': {},
                'by_method': {},
                'average_confidence': 0,
                'date_range': {},
                'recent_trend': []
            }
        
        # Count by severity
        severity_counts = {}
        for anomaly in anomalies:
            severity = anomaly.get('severity', 'medium')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by type
        type_counts = {}
        for anomaly in anomalies:
            anomaly_type = anomaly.get('type', 'unknown')
            type_counts[anomaly_type] = type_counts.get(anomaly_type, 0) + 1
        
        # Count by method
        method_counts = {}
        for anomaly in anomalies:
            method = anomaly.get('method', 'unknown')
            method_counts[method] = method_counts.get(method, 0) + 1
        
        # Calculate average confidence
        confidences = [a.get('confidence', 0.5) for a in anomalies if a.get('confidence') is not None]
        avg_confidence = np.mean(confidences) if confidences else 0.5
        
        # Date range
        dates = [a.get('date') for a in anomalies if a.get('date')]
        if dates:
            date_objects = [pd.to_datetime(d) for d in dates if d]
            if date_objects:
                min_date = min(date_objects).strftime('%Y-%m-%d')
                max_date = max(date_objects).strftime('%Y-%m-%d')
            else:
                min_date = max_date = None
        else:
            min_date = max_date = None
        
        # Recent trend (last 30 days)
        recent_date = datetime.now() - timedelta(days=30)
        recent_anomalies = [
            a for a in anomalies 
            if a.get('date') and pd.to_datetime(a['date']) > recent_date
        ]
        
        # Group recent anomalies by day
        recent_trend = {}
        for anomaly in recent_anomalies:
            date = anomaly.get('date')
            if date:
                recent_trend[date] = recent_trend.get(date, 0) + 1
        
        return {
            'total_count': len(anomalies),
            'by_severity': severity_counts,
            'by_type': type_counts,
            'by_method': method_counts,
            'average_confidence': round(avg_confidence, 3),
            'date_range': {
                'start': min_date,
                'end': max_date
            },
            'recent_trend': dict(sorted(recent_trend.items())),
            'critical_count': severity_counts.get('critical', 0),
            'high_count': severity_counts.get('high', 0),
            'medium_count': severity_counts.get('medium', 0),
            'low_count': severity_counts.get('low', 0)
        }
    
    @staticmethod
    def prioritize_anomalies(anomalies: List[Dict]) -> List[Dict]:
        """Prioritize anomalies based on severity, confidence, and recency"""
        if not anomalies:
            return []
        
        def priority_score(anomaly):
            score = 0
            
            # Severity scoring
            severity_scores = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
            severity = anomaly.get('severity', 'medium')
            score += severity_scores.get(severity, 2) * 10
            
            # Confidence scoring
            confidence = anomaly.get('confidence', 0.5)
            score += confidence * 5
            
            # Recency scoring (more recent = higher priority)
            date_str = anomaly.get('date')
            if date_str:
                try:
                    date_obj = pd.to_datetime(date_str)
                    days_ago = (datetime.now() - date_obj.to_pydatetime()).days
                    recency_score = max(0, 5 - days_ago / 30)  # Decay over 30 days
                    score += recency_score
                except:
                    pass
            
            return score
        
        # Sort by priority score (descending)
        prioritized = sorted(anomalies, key=priority_score, reverse=True)
        
        # Add priority rank
        for i, anomaly in enumerate(prioritized):
            anomaly['priority_rank'] = i + 1
            anomaly['priority_score'] = priority_score(anomaly)
        
        return prioritized
    
    @staticmethod
    def generate_anomaly_summary(anomalies: List[Dict]) -> Dict:
        """Generate a human-readable summary of anomalies"""
        if not anomalies:
            return {
                'summary': 'No anomalies detected.',
                'key_insights': [],
                'recommendations': []
            }
        
        stats = AnomalyUtils.calculate_anomaly_statistics(anomalies)
        prioritized = AnomalyUtils.prioritize_anomalies(anomalies)
        
        # Generate summary text
        total = stats['total_count']
        critical = stats['critical_count']
        high = stats['high_count']
        
        summary_parts = []
        summary_parts.append(f"Detected {total} anomalies")
        
        if critical > 0:
            summary_parts.append(f"{critical} critical")
        if high > 0:
            summary_parts.append(f"{high} high priority")
        
        summary = ", ".join(summary_parts) + "."
        
        # Key insights
        insights = []
        
        # Most common anomaly type
        if stats['by_type']:
            most_common_type = max(stats['by_type'], key=stats['by_type'].get)
            insights.append(f"Most common issue: {most_common_type} ({stats['by_type'][most_common_type]} occurrences)")
        
        # Recent trend
        recent_count = len([a for a in anomalies if a.get('date') and pd.to_datetime(a['date']) > datetime.now() - timedelta(days=7)])
        if recent_count > 0:
            insights.append(f"{recent_count} anomalies in the last 7 days")
        
        # High confidence anomalies
        high_confidence = len([a for a in anomalies if a.get('confidence', 0) > 0.8])
        if high_confidence > 0:
            insights.append(f"{high_confidence} high-confidence detections")
        
        # Recommendations
        recommendations = []
        
        if critical > 0:
            recommendations.append("Immediate attention required for critical anomalies")
        
        if high > 5:
            recommendations.append("Consider reviewing processes - high number of priority issues")
        
        if stats['average_confidence'] < 0.6:
            recommendations.append("Review detection parameters - low average confidence")
        
        # Top anomaly recommendations
        top_anomalies = prioritized[:3]
        for anomaly in top_anomalies:
            if anomaly.get('severity') in ['critical', 'high']:
                recommendations.append(f"Address: {anomaly.get('description', 'High priority anomaly')}")
        
        return {
            'summary': summary,
            'key_insights': insights,
            'recommendations': recommendations[:5],  # Top 5 recommendations
            'top_anomalies': top_anomalies[:3]  # Top 3 anomalies
        }
    
    @staticmethod
    def export_anomalies_to_csv(anomalies: List[Dict], filename: str) -> bool:
        """Export anomalies to CSV file"""
        try:
            # Flatten anomalies for CSV export
            flattened = []
            for anomaly in anomalies:
                row = {
                    'id': anomaly.get('id'),
                    'type': anomaly.get('type'),
                    'severity': anomaly.get('severity'),
                    'confidence': anomaly.get('confidence'),
                    'date': anomaly.get('date'),
                    'description': anomaly.get('description'),
                    'value': anomaly.get('value'),
                    'threshold': anomaly.get('threshold'),
                    'method': anomaly.get('method'),
                    'priority_rank': anomaly.get('priority_rank'),
                    'priority_score': anomaly.get('priority_score')
                }
                
                # Add metadata fields
                metadata = anomaly.get('metadata', {})
                for key, value in metadata.items():
                    row[f'metadata_{key}'] = value
                
                flattened.append(row)
            
            # Create DataFrame and save to CSV
            df = pd.DataFrame(flattened)
            df.to_csv(filename, index=False)
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    @staticmethod
    def export_anomalies_to_json(anomalies: List[Dict], filename: str) -> bool:
        """Export anomalies to JSON file"""
        try:
            with open(filename, 'w') as f:
                json.dump(anomalies, f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return False
    
    @staticmethod
    def validate_anomaly_data(anomaly: Dict) -> Tuple[bool, List[str]]:
        """Validate anomaly data format"""
        errors = []
        
        # Required fields
        required_fields = ['type', 'severity', 'date']
        for field in required_fields:
            if field not in anomaly:
                errors.append(f"Missing required field: {field}")
        
        # Validate severity
        valid_severities = ['low', 'medium', 'high', 'critical']
        if 'severity' in anomaly and anomaly['severity'] not in valid_severities:
            errors.append(f"Invalid severity: {anomaly['severity']}")
        
        # Validate date
        if 'date' in anomaly:
            try:
                pd.to_datetime(anomaly['date'])
            except:
                errors.append(f"Invalid date format: {anomaly['date']}")
        
        # Validate confidence
        if 'confidence' in anomaly:
            confidence = anomaly['confidence']
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                errors.append(f"Invalid confidence value: {confidence}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def merge_duplicate_anomalies(anomalies: List[Dict], 
                                merge_threshold_hours: int = 24) -> List[Dict]:
        """Merge similar anomalies that occur close in time"""
        if len(anomalies) <= 1:
            return anomalies
        
        # Sort by date
        sorted_anomalies = sorted(anomalies, key=lambda x: x.get('date', ''))
        
        merged = []
        current_group = [sorted_anomalies[0]]
        
        for anomaly in sorted_anomalies[1:]:
            last_anomaly = current_group[-1]
            
            # Check if anomalies are similar and close in time
            if (anomaly.get('type') == last_anomaly.get('type') and
                anomaly.get('severity') == last_anomaly.get('severity')):
                
                # Check time difference
                try:
                    current_date = pd.to_datetime(anomaly.get('date'))
                    last_date = pd.to_datetime(last_anomaly.get('date'))
                    time_diff = (current_date - last_date).total_seconds() / 3600  # hours
                    
                    if time_diff <= merge_threshold_hours:
                        current_group.append(anomaly)
                        continue
                except:
                    pass
            
            # Add current group to merged and start new group
            if len(current_group) > 1:
                merged_anomaly = AnomalyUtils._merge_anomaly_group(current_group)
                merged.append(merged_anomaly)
            else:
                merged.append(current_group[0])
            
            current_group = [anomaly]
        
        # Handle last group
        if len(current_group) > 1:
            merged_anomaly = AnomalyUtils._merge_anomaly_group(current_group)
            merged.append(merged_anomaly)
        else:
            merged.append(current_group[0])
        
        return merged
    
    @staticmethod
    def _merge_anomaly_group(anomalies: List[Dict]) -> Dict:
        """Merge a group of similar anomalies"""
        if len(anomalies) == 1:
            return anomalies[0]
        
        # Use the first anomaly as base
        merged = anomalies[0].copy()
        
        # Update count
        merged['occurrence_count'] = len(anomalies)
        
        # Update date range
        dates = [a.get('date') for a in anomalies if a.get('date')]
        if dates:
            date_objects = [pd.to_datetime(d) for d in dates]
            merged['first_occurrence'] = min(date_objects).strftime('%Y-%m-%d')
            merged['last_occurrence'] = max(date_objects).strftime('%Y-%m-%d')
            merged['date'] = merged['last_occurrence']  # Use latest date as primary
        
        # Merge descriptions
        descriptions = [a.get('description', '') for a in anomalies if a.get('description')]
        if descriptions:
            merged['description'] = f"Repeated issue: {descriptions[0]}"
        
        # Update confidence (use average)
        confidences = [a.get('confidence', 0.5) for a in anomalies if a.get('confidence') is not None]
        if confidences:
            merged['confidence'] = np.mean(confidences)
        
        # Merge metadata
        all_metadata = {}
        for anomaly in anomalies:
            metadata = anomaly.get('metadata', {})
            for key, value in metadata.items():
                if key not in all_metadata:
                    all_metadata[key] = value
                elif isinstance(value, list):
                    all_metadata[key] = list(set(all_metadata[key] + value))
        
        merged['metadata'] = all_metadata
        
        return merged

class AnomalyConfig:
    """Configuration for anomaly detection"""
    
    DEFAULT_CONFIG = {
        'detection_methods': {
            'statistical': True,
            'machine_learning': True,
            'time_series': True
        },
        'thresholds': {
            'z_score': 2.5,
            'iqr_multiplier': 1.5,
            'isolation_forest_contamination': 0.1,
            'confidence_threshold': 0.7
        },
        'filters': {
            'min_severity': 'medium',
            'max_age_days': 365,
            'min_confidence': 0.5
        },
        'export': {
            'default_format': 'json',
            'include_metadata': True
        }
    }
    
    @classmethod
    def get_config(cls, custom_config: Dict = None) -> Dict:
        """Get configuration with custom overrides"""
        config = cls.DEFAULT_CONFIG.copy()
        
        if custom_config:
            # Deep merge custom config
            for section, values in custom_config.items():
                if section in config and isinstance(config[section], dict):
                    config[section].update(values)
                else:
                    config[section] = values
        
        return config
    
    @classmethod
    def validate_config(cls, config: Dict) -> Tuple[bool, List[str]]:
        """Validate configuration"""
        errors = []
        
        # Validate thresholds
        thresholds = config.get('thresholds', {})
        if 'z_score' in thresholds and not isinstance(thresholds['z_score'], (int, float)):
            errors.append("z_score threshold must be numeric")
        
        if 'confidence_threshold' in thresholds:
            conf_thresh = thresholds['confidence_threshold']
            if not isinstance(conf_thresh, (int, float)) or not 0 <= conf_thresh <= 1:
                errors.append("confidence_threshold must be between 0 and 1")
        
        # Validate filters
        filters = config.get('filters', {})
        if 'min_severity' in filters:
            valid_severities = ['low', 'medium', 'high', 'critical']
            if filters['min_severity'] not in valid_severities:
                errors.append(f"min_severity must be one of: {valid_severities}")
        
        return len(errors) == 0, errors
