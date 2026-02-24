import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SupplyChainRiskScorer:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def calculate_supplier_risk(self, supplier_data):
        """Calculate risk score for individual supplier"""
        risk_factors = {
            'delivery_performance': 0.3,
            'quality_score': 0.25,
            'financial_stability': 0.2,
            'geographic_risk': 0.15,
            'dependency_risk': 0.1
        }
        
        # Normalize scores (0-100 scale)
        delivery_score = 100 - supplier_data.get('on_time_delivery_rate', 0) * 100
        quality_score = 100 - supplier_data.get('quality_score', 0) * 100
        financial_score = supplier_data.get('financial_risk_score', 50)
        geographic_score = self._calculate_geographic_risk(supplier_data.get('country', 'Unknown'))
        dependency_score = supplier_data.get('dependency_ratio', 0.5) * 100
        
        total_risk = (
            delivery_score * risk_factors['delivery_performance'] +
            quality_score * risk_factors['quality_score'] +
            financial_score * risk_factors['financial_stability'] +
            geographic_score * risk_factors['geographic_risk'] +
            dependency_score * risk_factors['dependency_risk']
        )
        
        return {
            'supplier_id': supplier_data.get('id'),
            'risk_score': round(total_risk, 2),
            'risk_level': self._get_risk_level(total_risk),
            'risk_factors': {
                'delivery_performance': round(delivery_score, 2),
                'quality_score': round(quality_score, 2),
                'financial_stability': round(financial_score, 2),
                'geographic_risk': round(geographic_score, 2),
                'dependency_risk': round(dependency_score, 2)
            }
        }
    
    def calculate_inventory_risk(self, inventory_data):
        """Calculate inventory risk scores"""
        risks = []
        
        for item in inventory_data:
            # Stockout risk
            stockout_risk = self._calculate_stockout_risk(item)
            
            # Obsolescence risk
            obsolescence_risk = self._calculate_obsolescence_risk(item)
            
            # Holding cost risk
            holding_risk = self._calculate_holding_cost_risk(item)
            
            # Overall risk
            overall_risk = (stockout_risk * 0.5 + obsolescence_risk * 0.3 + holding_risk * 0.2)
            
            risks.append({
                'item_id': item.get('id'),
                'item_name': item.get('name'),
                'overall_risk': round(overall_risk, 2),
                'risk_level': self._get_risk_level(overall_risk),
                'risk_components': {
                    'stockout_risk': round(stockout_risk, 2),
                    'obsolescence_risk': round(obsolescence_risk, 2),
                    'holding_cost_risk': round(holding_risk, 2)
                }
            })
        
        return risks
    
    def predict_supply_chain_disruptions(self, historical_data, current_conditions):
        """Predict potential supply chain disruptions"""
        features = []
        labels = []
        
        # Prepare training data
        for record in historical_data:
            feature_vector = [
                record.get('supplier_performance', 0),
                record.get('inventory_levels', 0),
                record.get('demand_volatility', 0),
                record.get('weather_severity', 0),
                record.get('geopolitical_risk', 0),
                record.get('transportation_issues', 0)
            ]
            features.append(feature_vector)
            labels.append(record.get('disruption_occurred', 0))
        
        if len(features) < 10:
            return {'error': 'Insufficient historical data for prediction'}
        
        # Train model
        X = np.array(features)
        y = np.array(labels)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Predict current risk
        current_features = [
            current_conditions.get('supplier_performance', 0),
            current_conditions.get('inventory_levels', 0),
            current_conditions.get('demand_volatility', 0),
            current_conditions.get('weather_severity', 0),
            current_conditions.get('geopolitical_risk', 0),
            current_conditions.get('transportation_issues', 0)
        ]
        
        current_features_scaled = self.scaler.transform([current_features])
        disruption_probability = self.model.predict_proba(current_features_scaled)[0][1]
        
        # Generate risk scenarios
        scenarios = self._generate_risk_scenarios(current_conditions, disruption_probability)
        
        return {
            'disruption_probability': round(disruption_probability * 100, 2),
            'risk_level': self._get_risk_level(disruption_probability * 100),
            'model_accuracy': round(self.model.score(X_test_scaled, y_test) * 100, 2),
            'scenarios': scenarios,
            'recommended_actions': self._generate_recommendations(disruption_probability)
        }
    
    def _calculate_geographic_risk(self, country):
        """Calculate geographic risk based on country"""
        risk_map = {
            'China': 65, 'United States': 25, 'Germany': 20, 'Japan': 15,
            'India': 55, 'Brazil': 45, 'Mexico': 35, 'Canada': 15,
            'South Korea': 30, 'Taiwan': 40, 'Vietnam': 50, 'Unknown': 50
        }
        return risk_map.get(country, 50)
    
    def _calculate_stockout_risk(self, item):
        """Calculate stockout risk for inventory item"""
        current_stock = item.get('quantity', 0)
        min_stock = item.get('min_stock_level', 0)
        daily_demand = item.get('daily_demand', 1)
        
        if current_stock <= min_stock:
            return 90
        elif current_stock <= min_stock * 1.5:
            return 60
        elif current_stock <= min_stock * 2:
            return 30
        else:
            return 10
    
    def _calculate_obsolescence_risk(self, item):
        """Calculate obsolescence risk"""
        days_since_last_sale = item.get('days_since_last_sale', 0)
        category = item.get('category', 'general')
        
        base_risk = min(days_since_last_sale / 365 * 100, 100)
        
        # Category-specific adjustments
        category_multipliers = {
            'electronics': 1.5, 'fashion': 2.0, 'food': 0.5,
            'machinery': 0.8, 'general': 1.0
        }
        
        return base_risk * category_multipliers.get(category, 1.0)
    
    def _calculate_holding_cost_risk(self, item):
        """Calculate holding cost risk"""
        current_stock = item.get('quantity', 0)
        unit_cost = item.get('unit_price', 0)
        annual_holding_rate = 0.25  # 25% annual holding cost
        
        annual_holding_cost = current_stock * unit_cost * annual_holding_rate
        
        # Risk increases with high holding costs
        if annual_holding_cost > 10000:
            return 80
        elif annual_holding_cost > 5000:
            return 60
        elif annual_holding_cost > 1000:
            return 40
        else:
            return 20
    
    def _get_risk_level(self, score):
        """Convert risk score to risk level"""
        if score >= 80:
            return 'critical'
        elif score >= 60:
            return 'high'
        elif score >= 40:
            return 'medium'
        elif score >= 20:
            return 'low'
        else:
            return 'minimal'
    
    def _generate_risk_scenarios(self, current_conditions, probability):
        """Generate risk scenarios"""
        scenarios = []
        
        # Best case scenario
        best_case = max(0, probability - 20)
        scenarios.append({
            'scenario': 'Best Case',
            'probability': round(best_case, 2),
            'description': 'Optimal conditions, minimal disruptions'
        })
        
        # Most likely scenario
        scenarios.append({
            'scenario': 'Most Likely',
            'probability': round(probability, 2),
            'description': 'Current conditions continue as expected'
        })
        
        # Worst case scenario
        worst_case = min(100, probability + 30)
        scenarios.append({
            'scenario': 'Worst Case',
            'probability': round(worst_case, 2),
            'description': 'Multiple risk factors materialize'
        })
        
        return scenarios
    
    def _generate_recommendations(self, probability):
        """Generate risk mitigation recommendations"""
        recommendations = []
        
        if probability > 70:
            recommendations.extend([
                'Activate emergency response protocols',
                'Identify alternative suppliers immediately',
                'Increase safety stock levels',
                'Consider air freight for critical items'
            ])
        elif probability > 50:
            recommendations.extend([
                'Monitor supplier performance closely',
                'Review inventory buffer levels',
                'Prepare contingency plans'
            ])
        elif probability > 30:
            recommendations.extend([
                'Regular risk assessments',
                'Maintain standard safety stocks',
                'Supplier relationship management'
            ])
        else:
            recommendations.extend([
                'Continue normal operations',
                'Standard monitoring procedures'
            ])
        
        return recommendations

def generate_mock_supplier_data():
    """Generate mock supplier data for testing"""
    import random
    
    suppliers = []
    countries = ['China', 'United States', 'Germany', 'Japan', 'India', 'Brazil']
    
    for i in range(10):
        suppliers.append({
            'id': f'supplier_{i+1}',
            'name': f'Supplier {i+1}',
            'country': random.choice(countries),
            'on_time_delivery_rate': random.uniform(0.7, 0.98),
            'quality_score': random.uniform(0.8, 0.99),
            'financial_risk_score': random.uniform(10, 80),
            'dependency_ratio': random.uniform(0.1, 0.9)
        })
    
    return suppliers
