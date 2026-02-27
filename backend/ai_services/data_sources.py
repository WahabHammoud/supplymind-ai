"""
Data Sources Module for Anomaly Detection
Handles real-time data extraction from MongoDB collections
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from api.mongo import get_db
import logging

logger = logging.getLogger(__name__)

class SupplyChainDataSource:
    """Real-time data source for anomaly detection"""
    
    def __init__(self):
        self.db = get_db()
        
    def get_demand_data(self, days: int = 90) -> List[Dict]:
        """
        Extract demand data from sales orders for anomaly detection
        
        Args:
            days: Number of days of historical data to retrieve
            
        Returns:
            List of demand records with date and demand values
        """
        if self.db is None:
            raise ValueError("MongoDB connection required for demand data extraction")
        
        # Aggregate sales orders by date
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': (datetime.now() - timedelta(days=days)).isoformat()
                    },
                    'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced']}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': {
                                '$dateFromString': {
                                    'dateString': '$created_at',
                                    'format': '%Y-%m-%dT%H:%M:%S.%fZ'
                                }
                            }
                        }
                    },
                    'demand': {'$sum': '$total'},
                    'order_count': {'$sum': 1},
                    'avg_order_value': {'$avg': '$total'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        results = list(self.db.sales_orders.aggregate(pipeline))
        
        # Transform to expected format
        demand_data = []
        for result in results:
            demand_data.append({
                'date': result['_id'],
                'demand': int(result['demand']),
                'order_count': result['order_count'],
                'avg_order_value': float(result['avg_order_value'])
            })
        
        logger.info(f"Retrieved {len(demand_data)} days of demand data from MongoDB")
        return demand_data
    
    def get_inventory_data(self) -> List[Dict]:
        """
        Extract current inventory data for anomaly detection
        
        Returns:
            List of inventory records with stock levels and metrics
        """
        if self.db is None:
            raise ValueError("MongoDB connection required for inventory data extraction")
        
        # Get current inventory items
        inventory_items = list(self.db.inventory_items.find({
            'quantity_on_hand': {'$exists': True},
            'reorder_point': {'$exists': True}
        }))
        
        inventory_data = []
        for item in inventory_items:
            # Calculate days since last sale (query sales orders)
            last_sale_pipeline = [
                {
                    '$match': {
                        'item_id': item.get('sku', ''),
                        'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced']}
                    }
                },
                {'$sort': {'created_at': -1}},
                {'$limit': 1},
                {'$project': {'created_at': 1}}
            ]
            
            last_sale_result = list(self.db.sales_orders.aggregate(last_sale_pipeline))
            days_since_last_sale = 0
            
            if last_sale_result:
                last_sale_date = last_sale_result[0]['created_at']
                try:
                    # Parse the date and calculate days difference
                    from datetime import datetime
                    if isinstance(last_sale_date, str):
                        last_sale_dt = datetime.fromisoformat(last_sale_date.replace('Z', '+00:00'))
                    else:
                        last_sale_dt = last_sale_date
                    days_since_last_sale = (datetime.now() - last_sale_dt).days
                except:
                    days_since_last_sale = 0
            
            inventory_data.append({
                'id': item.get('sku', item.get('id', '')),
                'name': item.get('name', ''),
                'quantity_on_hand': item.get('quantity_on_hand', 0),
                'reorder_point': item.get('reorder_point', 0),
                'reorder_quantity': item.get('reorder_quantity', 0),
                'unit_cost': item.get('unit_cost', 0),
                'unit_price': item.get('unit_price', 0),
                'days_since_last_sale': days_since_last_sale,
                'location': item.get('location', ''),
                'category': item.get('category', ''),
                'supplier_id': item.get('supplier_id', '')
            })
        
        logger.info(f"Retrieved {len(inventory_data)} inventory items from MongoDB")
        return inventory_data
    
    def get_supplier_data(self) -> List[Dict]:
        """
        Extract supplier performance data for anomaly detection
        
        Returns:
            List of supplier records with performance metrics
        """
        if self.db is None:
            raise ValueError("MongoDB connection required for supplier data extraction")
        
        # Get supplier data and KPIs
        suppliers = list(self.db.suppliers.find())
        supplier_kpis = list(self.db.supplier_kpis.find())
        
        # Create supplier KPI lookup
        kpi_lookup = {kpi['supplier_id']: kpi for kpi in supplier_kpis}
        
        supplier_data = []
        for supplier in suppliers:
            supplier_id = supplier.get('id', '')
            kpi_data = kpi_lookup.get(supplier_id, {})
            
            supplier_data.append({
                'id': supplier_id,
                'name': supplier.get('name', ''),
                'country': supplier.get('country', ''),
                'city': supplier.get('city', ''),
                'category': supplier.get('category', ''),
                'financial_risk_score': kpi_data.get('financial_risk_score', 50),
                'dependency_ratio': kpi_data.get('dependency_ratio', 0.5),
                'on_time_delivery_rate': kpi_data.get('on_time_delivery_rate', 0.9),
                'quality_score': kpi_data.get('quality_score', 0.9),
                'avg_lead_time': kpi_data.get('avg_lead_time', 7),
                'order_count': kpi_data.get('order_count', 0),
                'total_value': kpi_data.get('total_value', 0)
            })
        
        logger.info(f"Retrieved {len(supplier_data)} suppliers from MongoDB")
        return supplier_data
    
    def get_price_data(self, days: int = 60) -> List[Dict]:
        """
        Extract price data from purchase orders for anomaly detection
        
        Args:
            days: Number of days of historical data to retrieve
            
        Returns:
            List of price records with date and price values
        """
        if self.db is None:
            raise ValueError("MongoDB connection required for price data extraction")
        
        # Aggregate purchase orders by date and item
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': (datetime.now() - timedelta(days=days)).isoformat()
                    },
                    'status': {'$in': ['confirmed', 'received', 'invoiced']}
                }
            },
            {
                '$group': {
                    '_id': {
                        'date': {
                            '$dateToString': {
                                'format': '%Y-%m-%d',
                                'date': {
                                    '$dateFromString': {
                                        'dateString': '$created_at',
                                        'format': '%Y-%m-%dT%H:%M:%S'
                                    }
                                }
                            }
                        },
                        'item_id': '$item_id'
                    },
                    'avg_unit_price': {'$avg': '$unit_price'},
                    'total_quantity': {'$sum': '$quantity'},
                    'order_count': {'$sum': 1}
                }
            },
            {'$sort': {'_id.date': 1, '_id.item_id': 1}}
        ]
        
        results = list(self.db.purchase_orders.aggregate(pipeline))
        
        # Transform to expected format
        price_data = []
        for result in results:
            price_data.append({
                'date': result['_id']['date'],
                'item_id': result['_id']['item_id'],
                'item_name': f"Product {result['_id']['item_id']}",
                'price': round(float(result['avg_unit_price']), 2),
                'quantity': result['total_quantity'],
                'order_count': result['order_count']
            })
        
        logger.info(f"Retrieved {len(price_data)} price records from MongoDB")
        return price_data
    
    def get_logistics_data(self, days: int = 30) -> List[Dict]:
        """
        Extract logistics data for anomaly detection
        
        Args:
            days: Number of days of historical data to retrieve
            
        Returns:
            List of logistics records with delivery and shipment data
        """
        if self.db is None:
            raise ValueError("MongoDB connection required for logistics data extraction")
        
        # Aggregate shipment data from purchase orders with delivery information
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': (datetime.now() - timedelta(days=days)).isoformat()
                    },
                    'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced']}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': {
                                '$dateFromString': {
                                    'dateString': '$created_at',
                                    'format': '%Y-%m-%dT%H:%M:%S'
                                }
                            }
                        }
                    },
                    'total_shipments': {'$sum': 1},
                    'on_time_shipments': {
                        '$sum': {
                            '$cond': [
                                {'$eq': ['$on_time_delivery', True]},
                                1,
                                0
                            ]
                        }
                    },
                    'avg_delay': {'$avg': '$delivery_delay_days'},
                    'total_value': {'$sum': '$total'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        try:
            results = list(self.db.purchase_orders.aggregate(pipeline))
        except:
            # If the logistics-specific fields don't exist, create basic logistics data
            results = []
        
        # Transform to expected format
        logistics_data = []
        for result in results:
            total_shipments = result['total_shipments']
            on_time_shipments = result['on_time_shipments']
            on_time_rate = on_time_shipments / total_shipments if total_shipments > 0 else 0
            
            logistics_data.append({
                'date': result['_id'],
                'total_shipments': total_shipments,
                'on_time_shipments': on_time_shipments,
                'on_time_rate': on_time_rate,
                'avg_delay': result['avg_delay'] or 0,
                'total_value': result['total_value']
            })
        
        logger.info(f"Retrieved {len(logistics_data)} logistics records from MongoDB")
        return logistics_data
    
    def validate_data_quality(self, data: List[Dict], data_type: str) -> bool:
        """
        Validate data quality before anomaly detection
        
        Args:
            data: Data to validate
            data_type: Type of data (demand, inventory, supplier, price)
            
        Returns:
            True if data passes validation, False otherwise
        """
        if not data:
            logger.error(f"No {data_type} data available")
            return False
        
        try:
            if data_type == 'demand':
                required_fields = ['date', 'demand']
                for record in data:
                    for field in required_fields:
                        if field not in record:
                            logger.error(f"Missing required field '{field}' in demand data")
                            return False
                        if field == 'demand' and record[field] < 0:
                            logger.error(f"Negative demand value: {record[field]}")
                            return False
            
            elif data_type == 'inventory':
                required_fields = ['id', 'quantity_on_hand', 'reorder_point']
                for record in data:
                    for field in required_fields:
                        if field not in record:
                            logger.error(f"Missing required field '{field}' in inventory data")
                            return False
                        if field in ['quantity_on_hand', 'reorder_point'] and record[field] < 0:
                            logger.error(f"Negative inventory value for {field}: {record[field]}")
                            return False
            
            elif data_type == 'supplier':
                required_fields = ['id', 'name']
                for record in data:
                    for field in required_fields:
                        if field not in record:
                            logger.error(f"Missing required field '{field}' in supplier data")
                            return False
            
            elif data_type == 'price':
                required_fields = ['date', 'item_id', 'price']
                for record in data:
                    for field in required_fields:
                        if field not in record:
                            logger.error(f"Missing required field '{field}' in price data")
                            return False
                        if field == 'price' and record[field] < 0:
                            logger.error(f"Negative price value: {record[field]}")
                            return False
            
            elif data_type == 'logistics':
                required_fields = ['date', 'total_shipments']
                for record in data:
                    for field in required_fields:
                        if field not in record:
                            logger.error(f"Missing required field '{field}' in logistics data")
                            return False
            
            logger.info(f"Data quality validation passed for {data_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error validating {data_type} data: {e}")
            return False

    def _generate_fallback_demand_data(self, days: int) -> List[Dict]:
        """Generate fallback demand data when MongoDB is not available"""
        logger.info("Using mock demand data")
        import random
        data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            current_date = base_date + timedelta(days=i)
            demand = random.randint(10, 100)
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'demand': demand,
                'order_count': random.randint(1, 10),
                'avg_order_value': round(random.uniform(10, 100), 2)
            })
        
        return data
    
    def _generate_fallback_inventory_data(self) -> List[Dict]:
        """Generate fallback inventory data when MongoDB is not available"""
        logger.info("Using mock inventory data")
        return [
            {
                'id': f'item_{i}',
                'name': f'Product {i}',
                'quantity_on_hand': 100 - i * 15,
                'reorder_point': 20,
                'reorder_quantity': 50,
                'unit_cost': 50 + i * 10,
                'unit_price': 75 + i * 15,
                'days_since_last_sale': i * 20,
                'location': f'Warehouse {chr(65 + i % 3)}',
                'category': 'Electronics',
                'supplier_id': f'supplier_{i % 5}'
            }
            for i in range(15)
        ]
    
    def _generate_fallback_supplier_data(self) -> List[Dict]:
        """Generate fallback supplier data when MongoDB is not available"""
        logger.info("Using mock supplier data")
        countries = ['China', 'United States', 'Germany', 'India', 'Brazil']
        return [
            {
                'id': f'supplier_{i}',
                'name': f'Supplier {i}',
                'country': countries[i % 5],
                'city': f'City {i}',
                'category': 'Manufacturing',
                'financial_risk_score': 20 + i * 8,
                'dependency_ratio': 0.1 + i * 0.08,
                'on_time_delivery_rate': 0.95 - i * 0.02,
                'quality_score': 0.98 - i * 0.01,
                'avg_lead_time': 7 + i * 2,
                'order_count': 50 + i * 10,
                'total_value': 10000 + i * 5000
            }
            for i in range(10)
        ]
    
    def _generate_fallback_price_data(self, days: int) -> List[Dict]:
        """Generate fallback price data when MongoDB is not available"""
        try:
            from anomaly_detection import generate_mock_price_data
        except ImportError:
            # Handle relative import
            import sys
            import os
            sys.path.append(os.path.dirname(__file__))
            from anomaly_detection import generate_mock_price_data
        
        logger.info("Using mock price data")
        return generate_mock_price_data(days)
    
    def _generate_fallback_logistics_data(self, days: int) -> List[Dict]:
        """Generate fallback logistics data when MongoDB is not available"""
        import random
        logger.info("Using mock logistics data")
        
        data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            current_date = base_date + timedelta(days=i)
            total_shipments = random.randint(10, 50)
            on_time_rate = random.uniform(0.8, 0.98)
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'total_shipments': total_shipments,
                'on_time_shipments': int(total_shipments * on_time_rate),
                'on_time_rate': on_time_rate,
                'avg_delay': random.uniform(0, 5),
                'total_value': random.uniform(10000, 100000)
            })
        
        return data
