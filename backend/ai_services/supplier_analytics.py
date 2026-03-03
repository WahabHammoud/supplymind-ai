"""
Supplier Analytics Service

This service provides advanced analytics for supplier performance including:
- Dynamic baseline calculation
- Peer group analysis and benchmarking
- Seasonal pattern detection
- Contextual factor analysis
- Enhanced anomaly detection
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
from uuid import uuid4
from dataclasses import dataclass
from enum import Enum
import warnings
warnings.filterwarnings('ignore')

from shared.models import (
    Supplier, SupplierKPI, SupplierBaseline, SupplierAnomalyDetection,
    SupplierGroup, SupplierPerformanceContext
)

class GroupingCriteria(Enum):
    INDUSTRY = "industry"
    REGION = "region"
    SIZE = "size"
    CATEGORY = "category"
    CUSTOM = "custom"

class BaselineMethod(Enum):
    ROLLING_AVERAGE = "rolling_average"
    SEASONAL_ADJUSTED = "seasonal_adjusted"
    PEER_GROUP = "peer_group"
    ML_PREDICTED = "ml_predicted"

@dataclass
class SupplierMetrics:
    """Container for supplier performance metrics"""
    supplier_id: str
    metrics: Dict[str, float]
    timestamps: List[datetime]
    data_quality: float

class SupplierGroupingService:
    """Service for supplier grouping and classification"""
    
    def __init__(self):
        self.grouping_rules = {
            GroupingCriteria.INDUSTRY: self._group_by_industry,
            GroupingCriteria.REGION: self._group_by_region,
            GroupingCriteria.SIZE: self._group_by_size,
            GroupingCriteria.CATEGORY: self._group_by_category,
            GroupingCriteria.CUSTOM: self._group_by_custom
        }
    
    def create_supplier_groups(self, suppliers: List[Dict], 
                              criteria: GroupingCriteria) -> List[SupplierGroup]:
        """Create supplier groups based on specified criteria"""
        grouping_func = self.grouping_rules.get(criteria, self._group_by_custom)
        return grouping_func(suppliers)
    
    def _group_by_industry(self, suppliers: List[Dict]) -> List[SupplierGroup]:
        """Group suppliers by industry/sector"""
        groups = {}
        for supplier in suppliers:
            industry = supplier.get('industry', supplier.get('category', 'Unknown'))
            if industry not in groups:
                groups[industry] = {
                    'name': f"Industry: {industry}",
                    'description': f"Suppliers in {industry} industry",
                    'grouping_criteria': GroupingCriteria.INDUSTRY.value,
                    'grouping_parameters': {'industry': industry},
                    'supplier_ids': []
                }
            groups[industry]['supplier_ids'].append(supplier['id'])
        
        return [SupplierGroup(**group_data) for group_data in groups.values()]
    
    def _group_by_region(self, suppliers: List[Dict]) -> List[SupplierGroup]:
        """Group suppliers by geographic region"""
        groups = {}
        for supplier in suppliers:
            country = supplier.get('country', 'Unknown')
            region = self._map_country_to_region(country)
            if region not in groups:
                groups[region] = {
                    'name': f"Region: {region}",
                    'description': f"Suppliers in {region} region",
                    'grouping_criteria': GroupingCriteria.REGION.value,
                    'grouping_parameters': {'region': region},
                    'supplier_ids': []
                }
            groups[region]['supplier_ids'].append(supplier['id'])
        
        return [SupplierGroup(**group_data) for group_data in groups.values()]
    
    def _group_by_size(self, suppliers: List[Dict]) -> List[SupplierGroup]:
        """Group suppliers by size (based on order volume or revenue)"""
        groups = {
            'Small': {'name': 'Size: Small', 'supplier_ids': []},
            'Medium': {'name': 'Size: Medium', 'supplier_ids': []},
            'Large': {'name': 'Size: Large', 'supplier_ids': []},
            'Enterprise': {'name': 'Size: Enterprise', 'supplier_ids': []}
        }
        
        # Calculate size metrics
        supplier_sizes = []
        for supplier in suppliers:
            size_metric = self._calculate_supplier_size(supplier)
            supplier_sizes.append((supplier['id'], size_metric))
        
        # Sort by size and create quartiles
        supplier_sizes.sort(key=lambda x: x[1])
        n = len(supplier_sizes)
        quartiles = [n // 4, n // 2, 3 * n // 4]
        
        size_labels = ['Small', 'Medium', 'Large', 'Enterprise']
        for i, (supplier_id, size) in enumerate(supplier_sizes):
            if i < quartiles[0]:
                label = 'Small'
            elif i < quartiles[1]:
                label = 'Medium'
            elif i < quartiles[2]:
                label = 'Large'
            else:
                label = 'Enterprise'
            groups[label]['supplier_ids'].append(supplier_id)
        
        result = []
        for label, data in groups.items():
            if data['supplier_ids']:  # Only include non-empty groups
                result.append(SupplierGroup(
                    name=data['name'],
                    description=f"Suppliers of {label} size",
                    grouping_criteria=GroupingCriteria.SIZE.value,
                    grouping_parameters={'size_category': label},
                    supplier_ids=data['supplier_ids']
                ))
        
        return result
    
    def _group_by_category(self, suppliers: List[Dict]) -> List[SupplierGroup]:
        """Group suppliers by product/service category"""
        groups = {}
        for supplier in suppliers:
            categories = supplier.get('categories', [])
            if isinstance(categories, str):
                categories = [categories]
            
            for category in categories:
                if category not in groups:
                    groups[category] = {
                        'name': f"Category: {category}",
                        'description': f"Suppliers providing {category}",
                        'grouping_criteria': GroupingCriteria.CATEGORY.value,
                        'grouping_parameters': {'category': category},
                        'supplier_ids': []
                    }
                groups[category]['supplier_ids'].append(supplier['id'])
        
        return [SupplierGroup(**group_data) for group_data in groups.values()]
    
    def _group_by_custom(self, suppliers: List[Dict]) -> List[SupplierGroup]:
        """Custom grouping based on multiple factors"""
        # This could be based on business logic, ML clustering, etc.
        # For now, return a single group with all suppliers
        return [SupplierGroup(
            name="All Suppliers",
            description="All suppliers in the system",
            grouping_criteria=GroupingCriteria.CUSTOM.value,
            grouping_parameters={},
            supplier_ids=[s['id'] for s in suppliers]
        )]
    
    def _map_country_to_region(self, country: str) -> str:
        """Map country to geographic region"""
        region_mapping = {
            'United States': 'North America',
            'Canada': 'North America',
            'Mexico': 'North America',
            'China': 'Asia Pacific',
            'Japan': 'Asia Pacific',
            'South Korea': 'Asia Pacific',
            'India': 'Asia Pacific',
            'Vietnam': 'Asia Pacific',
            'Taiwan': 'Asia Pacific',
            'Germany': 'Europe',
            'United Kingdom': 'Europe',
            'France': 'Europe',
            'Italy': 'Europe',
            'Spain': 'Europe',
            'Brazil': 'South America',
            'Argentina': 'South America',
            'Chile': 'South America',
            'Australia': 'Oceania',
            'New Zealand': 'Oceania'
        }
        return region_mapping.get(country, 'Other')
    
    def _calculate_supplier_size(self, supplier: Dict) -> float:
        """Calculate supplier size metric based on available data"""
        # Use total order value, order count, or other metrics
        total_value = supplier.get('total_value', 0)
        order_count = supplier.get('order_count', 0)
        
        # Weighted combination of metrics
        size_score = float(total_value) * 0.7 + float(order_count) * 1000 * 0.3
        return size_score

class SupplierBaselineService:
    """Service for calculating and managing supplier performance baselines"""
    
    def __init__(self):
        self.default_window_days = 90
        self.min_data_points = 10
    
    def calculate_supplier_baseline(self, supplier_kpis: List[SupplierKPI], 
                                  metric_name: str,
                                  method: BaselineMethod = BaselineMethod.ROLLING_AVERAGE,
                                  peer_group_data: Optional[List[SupplierKPI]] = None) -> SupplierBaseline:
        """Calculate dynamic baseline for a specific supplier metric"""
        
        # Filter data for the specific metric
        metric_data = [kpi for kpi in supplier_kpis if hasattr(kpi, metric_name) and 
                      getattr(kpi, metric_name) is not None]
        
        if len(metric_data) < self.min_data_points:
            # Fallback to simple average if insufficient data
            values = [getattr(kpi, metric_name) for kpi in metric_data]
            baseline_value = np.mean(values) if values else 0.0
            confidence_score = 0.3  # Low confidence with limited data
        else:
            baseline_value, confidence_score = self._calculate_baseline_by_method(
                metric_data, metric_name, method, peer_group_data
            )
        
        # Calculate additional metadata
        volatility_score = self._calculate_volatility(metric_data, metric_name)
        trend_direction = self._calculate_trend(metric_data, metric_name)
        seasonal_adjustments = self._calculate_seasonal_adjustments(metric_data, metric_name)
        
        # Get data period
        dates = [kpi.kpi_date for kpi in metric_data]
        data_period_start = min(dates) if dates else datetime.now() - timedelta(days=30)
        data_period_end = max(dates) if dates else datetime.now()
        
        return SupplierBaseline(
            tenant_id=metric_data[0].tenant_id if metric_data else str(uuid4()),
            supplier_id=metric_data[0].supplier_id if metric_data else str(uuid4()),
            metric_name=metric_name,
            baseline_value=baseline_value,
            calculation_method=method.value,
            peer_group_id=None,  # Will be set by caller if applicable
            seasonal_adjustments=seasonal_adjustments,
            confidence_score=confidence_score,
            data_period_start=data_period_start,
            data_period_end=data_period_end,
            volatility_score=volatility_score,
            trend_direction=trend_direction
        )
    
    def _calculate_baseline_by_method(self, metric_data: List[SupplierKPI], 
                                    metric_name: str, method: BaselineMethod,
                                    peer_group_data: Optional[List[SupplierKPI]]) -> Tuple[float, float]:
        """Calculate baseline using specified method"""
        
        if method == BaselineMethod.ROLLING_AVERAGE:
            return self._rolling_average_baseline(metric_data, metric_name)
        elif method == BaselineMethod.SEASONAL_ADJUSTED:
            return self._seasonal_adjusted_baseline(metric_data, metric_name)
        elif method == BaselineMethod.PEER_GROUP and peer_group_data:
            return self._peer_group_baseline(metric_data, peer_group_data, metric_name)
        elif method == BaselineMethod.ML_PREDICTED:
            return self._ml_predicted_baseline(metric_data, metric_name)
        else:
            # Fallback to rolling average
            return self._rolling_average_baseline(metric_data, metric_name)
    
    def _rolling_average_baseline(self, metric_data: List[SupplierKPI], metric_name: str) -> Tuple[float, float]:
        """Calculate baseline using rolling average"""
        values = [getattr(kpi, metric_name) for kpi in metric_data]
        
        # Use weighted average (more recent data gets higher weight)
        weights = np.exp(np.linspace(-1, 0, len(values)))
        weights = weights / weights.sum()
        
        baseline_value = np.average(values, weights=weights)
        
        # Confidence based on data consistency and volume
        std_dev = np.std(values)
        confidence_score = max(0.3, min(0.9, 1.0 - (std_dev / np.mean(values)) if np.mean(values) > 0 else 0.5))
        
        return baseline_value, confidence_score
    
    def _seasonal_adjusted_baseline(self, metric_data: List[SupplierKPI], metric_name: str) -> Tuple[float, float]:
        """Calculate baseline with seasonal adjustments"""
        # Create DataFrame with proper structure
        data_dict = {
            'value': [getattr(kpi, metric_name) for kpi in metric_data],
            'kpi_date': [kpi.kpi_date for kpi in metric_data]
        }
        df = pd.DataFrame(data_dict)
        df['date'] = df['kpi_date']
        df['month'] = pd.to_datetime(df['date']).dt.month
        
        # Calculate monthly averages
        monthly_avg = df.groupby('month')['value'].mean()
        overall_avg = df['value'].mean()
        
        # Calculate seasonal adjustments
        seasonal_adjustments = (monthly_avg / overall_avg).to_dict()
        
        # Get current month for adjustment
        current_month = datetime.now().month
        seasonal_factor = seasonal_adjustments.get(current_month, 1.0)
        
        baseline_value = overall_avg * seasonal_factor
        
        # Higher confidence with seasonal adjustment
        confidence_score = 0.7
        
        return baseline_value, confidence_score
    
    def _peer_group_baseline(self, metric_data: List[SupplierKPI], 
                            peer_group_data: List[SupplierKPI], 
                            metric_name: str) -> Tuple[float, float]:
        """Calculate baseline based on peer group performance"""
        # Get supplier's values
        supplier_values = [getattr(kpi, metric_name) for kpi in metric_data]
        supplier_avg = np.mean(supplier_values)
        
        # Get peer group values
        peer_values = [getattr(kpi, metric_name) for kpi in peer_group_data 
                      if hasattr(kpi, metric_name) and getattr(kpi, metric_name) is not None]
        
        if not peer_values:
            return supplier_avg, 0.3
        
        peer_avg = np.mean(peer_values)
        peer_std = np.std(peer_values)
        
        # Weight supplier's own performance and peer group performance
        weight_supplier = 0.6
        weight_peers = 0.4
        
        baseline_value = weight_supplier * supplier_avg + weight_peers * peer_avg
        
        # Confidence based on how close supplier is to peer group
        deviation = abs(supplier_avg - peer_avg) / peer_std if peer_std > 0 else 0
        confidence_score = max(0.4, min(0.9, 1.0 - deviation))
        
        return baseline_value, confidence_score
    
    def _ml_predicted_baseline(self, metric_data: List[SupplierKPI], metric_name: str) -> Tuple[float, float]:
        """Calculate baseline using simple ML prediction"""
        # For now, use linear trend prediction
        # In a full implementation, this could use ARIMA, Prophet, etc.
        
        values = [getattr(kpi, metric_name) for kpi in metric_data]
        
        if len(values) < 3:
            return np.mean(values), 0.3
        
        # Simple linear trend
        x = np.arange(len(values))
        coeffs = np.polyfit(x, values, 1)
        trend_value = coeffs[0] * len(values) + coeffs[1]
        
        baseline_value = trend_value
        confidence_score = 0.6  # Moderate confidence for trend prediction
        
        return baseline_value, confidence_score
    
    def _calculate_volatility(self, metric_data: List[SupplierKPI], metric_name: str) -> float:
        """Calculate volatility score for the metric"""
        values = [getattr(kpi, metric_name) for kpi in metric_data]
        if len(values) < 2:
            return 0.0
        
        # Coefficient of variation as volatility measure
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        if mean_val == 0:
            return 0.0
        
        volatility = std_val / mean_val
        return min(1.0, volatility)  # Cap at 1.0
    
    def _calculate_trend(self, metric_data: List[SupplierKPI], metric_name: str) -> str:
        """Calculate trend direction for the metric"""
        values = [getattr(kpi, metric_name) for kpi in metric_data]
        if len(values) < 3:
            return "stable"
        
        # Simple linear trend
        x = np.arange(len(values))
        coeffs = np.polyfit(x, values, 1)
        slope = coeffs[0]
        
        # Determine trend based on slope magnitude relative to values
        mean_val = np.mean(values)
        if mean_val == 0:
            return "stable"
        
        relative_slope = slope / mean_val
        
        if relative_slope > 0.05:
            return "improving"
        elif relative_slope < -0.05:
            return "declining"
        else:
            return "stable"
    
    def _calculate_seasonal_adjustments(self, metric_data: List[SupplierKPI], metric_name: str) -> Dict[str, float]:
        """Calculate seasonal adjustments for each month"""
        if len(metric_data) < 12:  # Need at least one year of data
            return {}
        
        # Create DataFrame with proper structure
        data_dict = {
            'value': [getattr(kpi, metric_name) for kpi in metric_data],
            'kpi_date': [kpi.kpi_date for kpi in metric_data]
        }
        df = pd.DataFrame(data_dict)
        df['month'] = pd.to_datetime(df['kpi_date']).dt.month
        
        # Calculate monthly averages relative to overall average
        monthly_avg = df.groupby('month')['value'].mean()
        overall_avg = df['value'].mean()
        
        seasonal_adjustments = {}
        for month in range(1, 13):
            month_avg = monthly_avg.get(month, overall_avg)
            adjustment = month_avg / overall_avg if overall_avg > 0 else 1.0
            seasonal_adjustments[str(month)] = adjustment
        
        return seasonal_adjustments

class SupplierContextService:
    """Service for managing contextual factors affecting supplier performance"""
    
    def analyze_contextual_factors(self, supplier_id: str, 
                                 context_date: datetime) -> SupplierPerformanceContext:
        """Analyze contextual factors for a supplier on a specific date"""
        
        # This would integrate with external data sources
        # For now, provide a framework implementation
        
        context_factors = {
            'market_conditions': self._get_market_conditions(context_date),
            'geopolitical_factors': self._get_geopolitical_factors(supplier_id, context_date),
            'economic_indicators': self._get_economic_indicators(context_date),
            'weather_events': self._get_weather_events(supplier_id, context_date),
            'supply_chain_disruptions': self._get_supply_chain_disruptions(context_date),
            'internal_factors': self._get_internal_factors(supplier_id, context_date)
        }
        
        # Calculate confidence based on data availability
        available_factors = sum(1 for v in context_factors.values() if v)
        confidence_score = available_factors / len(context_factors)
        
        return SupplierPerformanceContext(
            supplier_id=supplier_id,
            context_date=context_date,
            confidence_score=confidence_score,
            **context_factors
        )
    
    def _get_market_conditions(self, date: datetime) -> Optional[Dict[str, Any]]:
        """Get market conditions for the date"""
        # This would integrate with market data APIs
        # For now, return None
        return None
    
    def _get_geopolitical_factors(self, supplier_id: str, date: datetime) -> Optional[List[str]]:
        """Get geopolitical factors affecting the supplier"""
        # This would check for trade restrictions, sanctions, etc.
        return None
    
    def _get_economic_indicators(self, date: datetime) -> Optional[Dict[str, float]]:
        """Get economic indicators for the date"""
        # This would get inflation rates, exchange rates, etc.
        return None
    
    def _get_weather_events(self, supplier_id: str, date: datetime) -> Optional[List[str]]:
        """Get weather events affecting the supplier"""
        # This would check for natural disasters, severe weather
        return None
    
    def _get_supply_chain_disruptions(self, date: datetime) -> Optional[List[str]]:
        """Get supply chain disruptions for the date"""
        # This would check for port closures, shipping delays, etc.
        return None
    
    def _get_internal_factors(self, supplier_id: str, date: datetime) -> Optional[Dict[str, Any]]:
        """Get internal factors affecting supplier performance"""
        # This would check for system changes, staffing issues, etc.
        return None
