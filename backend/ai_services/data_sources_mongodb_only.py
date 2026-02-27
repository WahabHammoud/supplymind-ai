"""
MongoDB-only Data Sources Module for Anomaly Detection
Handles real-time data extraction from MongoDB collections only
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from api.mongo import get_db
import logging

logger = logging.getLogger(__name__)

class SupplyChainDataSource:
    """Real-time data source for anomaly detection - MongoDB only"""
    
    def __init__(self):
        self.db = get_db()
        if self.db is None:
            raise ValueError("MongoDB connection is required. Please check your .env configuration.")
        
    def get_demand_data(self, days: int = 90) -> List[Dict]:
        """
        Extract demand data from sales orders for anomaly detection
        
        Args:
            days: Number of days of historical data to retrieve
            
        Returns:
            List of demand records with date and demand values
        """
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
                '$project': {
                    'date': {
                        '$dateFromString': {
                            'dateString': '$created_at',
                            'onError': None
                        }
                    },
                    'total': 1,
                    'order_count': {'$literal': 1}
                }
            },
            {
                '$match': {
                    'date': {'$ne': None}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': '$date'
                        }
                    },
                    'demand': {'$sum': '$total'},
                    'order_count': {'$sum': '$order_count'},
                    'avg_order_value': {'$avg': '$total'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        results = list(self.db.sales_orders.aggregate(pipeline))
        
        # Transform to expected format
        demand_data = []
        for result in results:
            try:
                demand_data.append({
                    'date': result['_id'],
                    'demand': int(result['demand']),
                    'order_count': result['order_count'],
                    'avg_order_value': float(result['avg_order_value'])
                })
            except (ValueError, TypeError) as e:
                logger.warning(f"Skipping invalid demand record: {result}, error: {e}")
                continue
        
        logger.info(f"Retrieved {len(demand_data)} days of demand data from MongoDB")
        return demand_data
    
    def get_inventory_data(self) -> List[Dict]:
        """
        Extract current inventory data for anomaly detection
        
        Returns:
            List of inventory records with stock levels and metrics
        """
        # Get current inventory items
        inventory_items = list(self.db.inventory_items.find({
            'quantity': {'$exists': True},
            'reorder_point': {'$exists': True}
        }))
        
        inventory_data = []
        for item in inventory_items:
            # Calculate days since last sale (query sales orders)
            last_sale_pipeline = [
                {
                    '$match': {
                        'item_id': item.get('product_sku', ''),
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
                    if isinstance(last_sale_date, str):
                        last_sale_dt = datetime.fromisoformat(last_sale_date.replace('Z', '+00:00'))
                    else:
                        last_sale_dt = last_sale_date
                    days_since_last_sale = (datetime.now() - last_sale_dt).days
                except:
                    days_since_last_sale = 0
            
            inventory_data.append({
                'id': item.get('product_sku', item.get('id', '')),
                'name': item.get('product_name', ''),
                'quantity_on_hand': item.get('quantity', 0),
                'reorder_point': item.get('reorder_point', 0),
                'reorder_quantity': item.get('maximum_stock_level', 0),
                'unit_cost': 0,  # Not available in current schema
                'unit_price': 0,  # Not available in current schema
                'days_since_last_sale': days_since_last_sale,
                'location': item.get('warehouse_name', ''),
                'category': 'General',  # Not available in current schema
                'supplier_id': ''  # Not available in current schema
            })
        
        logger.info(f"Retrieved {len(inventory_data)} inventory items from MongoDB")
        return inventory_data
    
    def get_supplier_data(self) -> List[Dict]:
        """
        Extract supplier performance data for anomaly detection
        
        Returns:
            List of supplier records with performance metrics
        """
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
                '$project': {
                    'date': {
                        '$dateFromString': {
                            'dateString': '$created_at',
                            'onError': None
                        }
                    },
                    'item_id': 1,
                    'unit_price': 1,
                    'quantity': 1,
                    'order_count': {'$literal': 1}
                }
            },
            {
                '$match': {
                    'date': {'$ne': None}
                }
            },
            {
                '$group': {
                    '_id': {
                        'date': {
                            '$dateToString': {
                                'format': '%Y-%m-%d',
                                'date': '$date'
                            }
                        },
                        'item_id': '$item_id'
                    },
                    'avg_unit_price': {'$avg': '$unit_price'},
                    'total_quantity': {'$sum': '$quantity'},
                    'order_count': {'$sum': '$order_count'}
                }
            },
            {'$sort': {'_id.date': 1, '_id.item_id': 1}}
        ]
        
        results = list(self.db.purchase_orders.aggregate(pipeline))
        
        # Transform to expected format
        price_data = []
        for result in results:
            try:
                price_data.append({
                    'date': result['_id']['date'],
                    'item_id': result['_id']['item_id'],
                    'item_name': f"Product {result['_id']['item_id']}",
                    'price': round(float(result['avg_unit_price']), 2),
                    'quantity': result['total_quantity'],
                    'order_count': result['order_count']
                })
            except (ValueError, TypeError) as e:
                logger.warning(f"Skipping invalid price record: {result}, error: {e}")
                continue
        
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
                '$project': {
                    'date': {
                        '$dateFromString': {
                            'dateString': '$created_at',
                            'onError': None
                        }
                    },
                    'on_time_delivery': 1,
                    'delivery_delay_days': 1,
                    'total': 1,
                    'shipment_count': {'$literal': 1}
                }
            },
            {
                '$match': {
                    'date': {'$ne': None}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': '$date'
                        }
                    },
                    'total_shipments': {'$sum': '$shipment_count'},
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
            try:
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
            except (ValueError, TypeError, ZeroDivisionError) as e:
                logger.warning(f"Skipping invalid logistics record: {result}, error: {e}")
                continue
        
        logger.info(f"Retrieved {len(logistics_data)} logistics records from MongoDB")
        return logistics_data
    
    def validate_data_quality(self, data: List[Dict], data_type: str) -> bool:
        """
        Validate data quality before anomaly detection
        
        Args:
            data: Data to validate
            data_type: Type of data (demand, inventory, supplier, price, logistics)
            
        Returns:
            True if data passes validation, False otherwise
        """
        if not data:
            logger.warning(f"No {data_type} data available")
            return False
        
        try:
            if data_type == 'demand':
                required_fields = ['date', 'demand']
                valid_records = 0
                for record in data:
                    for field in required_fields:
                        if field not in record or record[field] is None:
                            logger.warning(f"Missing or None field '{field}' in demand data")
                            continue
                        if field == 'demand' and (record[field] < 0 or not isinstance(record[field], (int, float))):
                            logger.warning(f"Invalid demand value: {record[field]}")
                            continue
                    valid_records += 1
                
                if valid_records == 0:
                    logger.error("No valid demand records found")
                    return False
                logger.info(f"Validated {valid_records}/{len(data)} demand records")
                return True
            
            elif data_type == 'inventory':
                required_fields = ['id', 'quantity_on_hand', 'reorder_point']
                valid_records = 0
                for record in data:
                    for field in required_fields:
                        if field not in record or record[field] is None:
                            logger.warning(f"Missing or None field '{field}' in inventory data")
                            continue
                        if field in ['quantity_on_hand', 'reorder_point'] and (record[field] < 0 or not isinstance(record[field], (int, float))):
                            logger.warning(f"Invalid inventory value for {field}: {record[field]}")
                            continue
                    valid_records += 1
                
                if valid_records == 0:
                    logger.error("No valid inventory records found")
                    return False
                logger.info(f"Validated {valid_records}/{len(data)} inventory records")
                return True
            
            elif data_type == 'supplier':
                required_fields = ['id', 'name']
                valid_records = 0
                for record in data:
                    for field in required_fields:
                        if field not in record or record[field] is None:
                            logger.warning(f"Missing or None field '{field}' in supplier data")
                            continue
                    valid_records += 1
                
                if valid_records == 0:
                    logger.error("No valid supplier records found")
                    return False
                logger.info(f"Validated {valid_records}/{len(data)} supplier records")
                return True
            
            elif data_type == 'price':
                required_fields = ['date', 'item_id', 'price']
                valid_records = 0
                for record in data:
                    for field in required_fields:
                        if field not in record or record[field] is None:
                            logger.warning(f"Missing or None field '{field}' in price data")
                            continue
                        if field == 'price' and (record[field] < 0 or not isinstance(record[field], (int, float))):
                            logger.warning(f"Invalid price value: {record[field]}")
                            continue
                    valid_records += 1
                
                if valid_records == 0:
                    logger.error("No valid price records found")
                    return False
                logger.info(f"Validated {valid_records}/{len(data)} price records")
                return True
            
            elif data_type == 'logistics':
                required_fields = ['date', 'total_shipments']
                valid_records = 0
                for record in data:
                    for field in required_fields:
                        if field not in record or record[field] is None:
                            logger.warning(f"Missing or None field '{field}' in logistics data")
                            continue
                        if field == 'total_shipments' and (record[field] < 0 or not isinstance(record[field], (int, float))):
                            logger.warning(f"Invalid logistics value for {field}: {record[field]}")
                            continue
                    valid_records += 1
                
                if valid_records == 0:
                    logger.error("No valid logistics records found")
                    return False
                logger.info(f"Validated {valid_records}/{len(data)} logistics records")
                return True
            
            logger.info(f"Data quality validation passed for {data_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error validating {data_type} data: {e}")
            return False
    
    def get_collection_stats(self) -> Dict[str, int]:
        """
        Get statistics about MongoDB collections
        
        Returns:
            Dictionary with collection counts
        """
        stats = {}
        
        collections = [
            'sales_orders',
            'inventory_items', 
            'suppliers',
            'supplier_kpis',
            'purchase_orders',
            'risk_events'
        ]
        
        for collection_name in collections:
            try:
                count = self.db[collection_name].count_documents({})
                stats[collection_name] = count
                logger.info(f"Collection {collection_name}: {count} documents")
            except Exception as e:
                logger.error(f"Error getting count for {collection_name}: {e}")
                stats[collection_name] = 0
        
        return stats
