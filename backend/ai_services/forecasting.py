import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SupplyChainForecaster:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def prepare_data(self, historical_data):
        """Prepare data for forecasting"""
        df = pd.DataFrame(historical_data)
        
        # Feature engineering
        df['date'] = pd.to_datetime(df['date'])
        df['day_of_week'] = df['date'].dt.dayofweek
        df['month'] = df['date'].dt.month
        df['quarter'] = df['date'].dt.quarter
        df['year'] = df['date'].dt.year
        
        # Lag features
        df['demand_lag_1'] = df['demand'].shift(1)
        df['demand_lag_7'] = df['demand'].shift(7)
        df['demand_lag_30'] = df['demand'].shift(30)
        
        # Rolling averages
        df['rolling_mean_7'] = df['demand'].rolling(window=7).mean()
        df['rolling_mean_30'] = df['demand'].rolling(window=30).mean()
        
        # Drop NaN values
        df = df.dropna()
        
        return df
    
    def train(self, historical_data):
        """Train the forecasting model"""
        df = self.prepare_data(historical_data)
        
        # Features for training
        features = ['day_of_week', 'month', 'quarter', 'year', 
                  'demand_lag_1', 'demand_lag_7', 'demand_lag_30',
                  'rolling_mean_7', 'rolling_mean_30']
        
        X = df[features]
        y = df['demand']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Calculate accuracy
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        return {
            'train_accuracy': train_score,
            'test_accuracy': test_score,
            'feature_importance': dict(zip(features, self.model.feature_importances_))
        }
    
    def forecast(self, current_data, days_ahead=30):
        """Generate demand forecast"""
        if not self.is_trained:
            raise ValueError("Model must be trained before forecasting")
        
        forecasts = []
        current_date = datetime.now()
        
        for i in range(days_ahead):
            forecast_date = current_date + timedelta(days=i)
            
            # Prepare features for prediction
            features = [
                forecast_date.weekday(),  # day_of_week
                forecast_date.month,      # month
                (forecast_date.month - 1) // 3 + 1,  # quarter
                forecast_date.year,       # year
                current_data.get('current_demand', 0),  # demand_lag_1
                current_data.get('demand_7_days_ago', 0),  # demand_lag_7
                current_data.get('demand_30_days_ago', 0), # demand_lag_30
                current_data.get('rolling_mean_7', 0),    # rolling_mean_7
                current_data.get('rolling_mean_30', 0)    # rolling_mean_30
            ]
            
            # Scale features and predict
            features_scaled = self.scaler.transform([features])
            prediction = self.model.predict(features_scaled)[0]
            
            forecasts.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'predicted_demand': max(0, int(prediction)),  # Ensure non-negative
                'confidence_interval': {
                    'lower': max(0, int(prediction * 0.8)),
                    'upper': int(prediction * 1.2)
                }
            })
        
        return forecasts
    
    def detect_anomalies(self, historical_data, threshold=2.0):
        """Detect anomalies in historical demand data"""
        df = self.prepare_data(historical_data)
        
        # Calculate residuals
        features = ['day_of_week', 'month', 'quarter', 'year', 
                  'demand_lag_1', 'demand_lag_7', 'demand_lag_30',
                  'rolling_mean_7', 'rolling_mean_30']
        
        X = df[features]
        y = df['demand']
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        residuals = y - predictions
        
        # Detect anomalies using standard deviation
        mean_residual = np.mean(residuals)
        std_residual = np.std(residuals)
        
        anomalies = []
        for i, residual in enumerate(residuals):
            if abs(residual - mean_residual) > threshold * std_residual:
                anomalies.append({
                    'date': df.iloc[i]['date'].strftime('%Y-%m-%d'),
                    'actual_demand': int(df.iloc[i]['demand']),
                    'predicted_demand': int(predictions[i]),
                    'deviation': float(residual),
                    'severity': 'high' if abs(residual) > threshold * 2 * std_residual else 'medium'
                })
        
        return anomalies

# Sample usage and mock data generator
def generate_mock_historical_data(days=365):
    """Generate mock historical data for testing"""
    import random
    
    data = []
    base_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        current_date = base_date + timedelta(days=i)
        
        # Simulate seasonal patterns
        seasonal_factor = 1.0 + 0.3 * np.sin(2 * np.pi * current_date.timetuple().tm_yday / 365)
        weekly_factor = 1.0 + 0.2 * np.sin(2 * np.pi * current_date.weekday() / 7)
        
        # Base demand with noise
        base_demand = 100
        demand = int(base_demand * seasonal_factor * weekly_factor + random.gauss(0, 20))
        
        data.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'demand': max(0, demand)
        })
    
    return data
