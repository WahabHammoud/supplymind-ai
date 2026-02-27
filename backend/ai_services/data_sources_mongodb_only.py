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


def _to_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def _parse_iso_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None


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
        # Aggregate sales orders by date (supports both total and total_amount schemas)
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': (datetime.now() - timedelta(days=days)).isoformat()
                    },
                    'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced', 'submitted', 'draft']}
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
                    'order_value': {'$ifNull': ['$total_amount', '$total']},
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
                    'demand': {'$sum': '$order_value'},
                    'order_count': {'$sum': '$order_count'},
                    'avg_order_value': {'$avg': '$order_value'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        results = list(self.db.sales_orders.aggregate(pipeline))
        if not results:
            fallback_pipeline = [
                {
                    '$match': {
                        'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced', 'submitted', 'draft']}
                    }
                },
                pipeline[1],
                pipeline[2],
                pipeline[3],
                pipeline[4],
            ]
            results = list(self.db.sales_orders.aggregate(fallback_pipeline))
        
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
        inventory_items = list(
            self.db.inventory_items.find(
                {
                    '$or': [
                        {'quantity': {'$exists': True}},
                        {'quantity_on_hand': {'$exists': True}},
                    ]
                }
            )
        )
        
        inventory_data = []
        latest_sale_doc = self.db.sales_orders.find_one(
            {'status': {'$in': ['confirmed', 'shipped', 'delivered', 'invoiced']}},
            sort=[('created_at', -1)],
        )
        latest_sale_dt = _parse_iso_datetime((latest_sale_doc or {}).get('created_at'))
        if latest_sale_dt:
            now_dt = datetime.now(latest_sale_dt.tzinfo) if latest_sale_dt.tzinfo else datetime.now()
            default_days_since_sale = (now_dt - latest_sale_dt).days
        else:
            default_days_since_sale = 0

        for item in inventory_items:
            quantity = item.get('quantity', item.get('quantity_on_hand', 0))
            reorder_point = item.get('reorder_point', item.get('minimum_stock_level', 0))
            reorder_qty = item.get('reorder_quantity', item.get('maximum_stock_level', 0))

            location = item.get('location', item.get('warehouse_name', ''))
            warehouse_name = location.split(' - ', 1)[0] if isinstance(location, str) else ''

            inventory_data.append({
                'id': item.get('product_id') or item.get('id') or item.get('external_id') or item.get('sku', ''),
                'name': item.get('product_name') or item.get('name', ''),
                'quantity_on_hand': int(quantity or 0),
                'reorder_point': int(reorder_point or 0),
                'reorder_quantity': int(reorder_qty or 0),
                'unit_cost': _to_float(item.get('unit_cost', item.get('cost')), 0.0),
                'unit_price': _to_float(item.get('unit_price', item.get('price')), 0.0),
                'days_since_last_sale': max(default_days_since_sale, 0),
                'location': warehouse_name or location,
                'category': item.get('category', item.get('subcategory', 'General')),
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
        suppliers = list(self.db.suppliers.find())
        supplier_kpis = list(self.db.supplier_kpis.find())

        # Build KPI lookup supporting both flat kpi_type docs and legacy aggregated rows.
        kpi_lookup: Dict[str, Dict[str, Any]] = {}
        for kpi in supplier_kpis:
            supplier_id = str(kpi.get('supplier_id', ''))
            if not supplier_id:
                continue
            holder = kpi_lookup.setdefault(supplier_id, {})
            if kpi.get('kpi_type'):
                holder[str(kpi.get('kpi_type'))] = _to_float(kpi.get('value'))
            else:
                holder.update(kpi)
        
        supplier_data = []
        for supplier in suppliers:
            supplier_id = str(supplier.get('id') or supplier.get('external_id') or supplier.get('_id') or '')
            kpi_data = kpi_lookup.get(supplier_id, {})

            total_orders = _to_float(kpi_data.get('total_orders', 0))
            on_time_orders = _to_float(kpi_data.get('on_time_orders', 0))
            on_time_rate = kpi_data.get('on_time_delivery_rate')
            if on_time_rate is None:
                on_time_rate = (on_time_orders / total_orders) if total_orders > 0 else 0.9

            quality_score = kpi_data.get('quality_score')
            if quality_score is None:
                quality_score = 0.9

            avg_lead_time = kpi_data.get('avg_lead_time', kpi_data.get('lead_time_days', 7))
            financial_risk = kpi_data.get('financial_risk_score', 50)
            dependency_ratio = kpi_data.get('dependency_ratio', 0.5)
            order_count = kpi_data.get('order_count', total_orders)
            total_value = kpi_data.get('total_value', 0)
            
            supplier_data.append({
                'id': supplier_id,
                'name': supplier.get('name', ''),
                'country': supplier.get('country', ''),
                'city': supplier.get('city', ''),
                'category': supplier.get('category', ''),
                'financial_risk_score': _to_float(financial_risk, 50),
                'dependency_ratio': _to_float(dependency_ratio, 0.5),
                'on_time_delivery_rate': _to_float(on_time_rate, 0.9),
                'quality_score': _to_float(quality_score, 0.9),
                'avg_lead_time': _to_float(avg_lead_time, 7),
                'order_count': int(_to_float(order_count, 0)),
                'total_value': _to_float(total_value, 0),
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
        # Aggregate purchase orders by date and item (supports multiple schemas)
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': (datetime.now() - timedelta(days=days)).isoformat()
                    },
                    'status': {'$in': ['confirmed', 'approved', 'received', 'delivered', 'invoiced']}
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
                    'item_id': {'$ifNull': ['$item_id', {'$ifNull': ['$product_id', '$supplier_id']}]},
                    'unit_price': {'$ifNull': ['$unit_price', {'$ifNull': ['$price', {'$ifNull': ['$total_amount', '$total']}]}]},
                    'quantity': {'$ifNull': ['$quantity', 1]},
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
        if not results:
            fallback_pipeline = [
                {
                    '$match': {
                        'status': {'$in': ['confirmed', 'approved', 'received', 'delivered', 'invoiced']}
                    }
                },
                pipeline[1],
                pipeline[2],
                pipeline[3],
                pipeline[4],
            ]
            results = list(self.db.purchase_orders.aggregate(fallback_pipeline))
        
        # Transform to expected format
        price_data = []
        for result in results:
            try:
                price_data.append({
                    'date': result['_id']['date'],
                    'item_id': result['_id']['item_id'] or 'unknown-item',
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
                    'order_value': {'$ifNull': ['$total_amount', '$total']},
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
                    'total_value': {'$sum': '$order_value'}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        try:
            results = list(self.db.purchase_orders.aggregate(pipeline))
        except Exception:
            results = []

        # Fallback for schemas without on_time_delivery / delivery_delay_days fields.
        if not results:
            grouped: Dict[str, Dict[str, Any]] = {}
            docs = list(
                self.db.purchase_orders.find(
                    {'created_at': {'$gte': (datetime.now() - timedelta(days=days)).isoformat()}},
                    {
                        'created_at': 1,
                        'status': 1,
                        'updated_at': 1,
                        'delivery_date': 1,
                        'expected_receipt_at': 1,
                        'promised_date': 1,
                        'total_amount': 1,
                        'total': 1,
                    },
                )
            )
            if not docs:
                docs = list(
                    self.db.purchase_orders.find(
                        {},
                        {
                            'created_at': 1,
                            'status': 1,
                            'updated_at': 1,
                            'delivery_date': 1,
                            'expected_receipt_at': 1,
                            'promised_date': 1,
                            'total_amount': 1,
                            'total': 1,
                        },
                    )
                )
            for doc in docs:
                created_dt = _parse_iso_datetime(doc.get('created_at'))
                if not created_dt:
                    continue
                day_key = created_dt.date().isoformat()
                bucket = grouped.setdefault(
                    day_key,
                    {
                        '_id': day_key,
                        'total_shipments': 0,
                        'on_time_shipments': 0,
                        'delay_values': [],
                        'total_value': 0.0,
                    },
                )
                bucket['total_shipments'] += 1
                bucket['total_value'] += _to_float(doc.get('total_amount', doc.get('total')), 0.0)

                status = str(doc.get('status', '')).lower()
                expected_dt = (
                    _parse_iso_datetime(doc.get('delivery_date'))
                    or _parse_iso_datetime(doc.get('expected_receipt_at'))
                    or _parse_iso_datetime(doc.get('promised_date'))
                )
                actual_dt = _parse_iso_datetime(doc.get('updated_at'))
                if status in {'delivered', 'received'} and expected_dt and actual_dt:
                    delay_days = max((actual_dt.date() - expected_dt.date()).days, 0)
                    bucket['delay_values'].append(delay_days)
                    if delay_days == 0:
                        bucket['on_time_shipments'] += 1

            results = []
            for day_key in sorted(grouped.keys()):
                bucket = grouped[day_key]
                delays = bucket.pop('delay_values')
                bucket['avg_delay'] = (sum(delays) / len(delays)) if delays else 0
                results.append(bucket)
        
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
            validation_rules = {
                'demand': (['date', 'demand'], ['demand']),
                'inventory': (['id', 'quantity_on_hand', 'reorder_point'], ['quantity_on_hand', 'reorder_point']),
                'supplier': (['id', 'name'], []),
                'price': (['date', 'item_id', 'price'], ['price']),
                'logistics': (['date', 'total_shipments'], ['total_shipments']),
            }

            required_fields, numeric_fields = validation_rules.get(data_type, ([], []))
            valid_records = 0
            for record in data:
                missing = [field for field in required_fields if field not in record or record[field] is None]
                if missing:
                    logger.warning(f"Missing required fields in {data_type} data: {missing}")
                    continue

                invalid_numeric = False
                for field in numeric_fields:
                    value = record.get(field)
                    if not isinstance(value, (int, float)) or value < 0:
                        logger.warning(f"Invalid numeric value for {field}: {value}")
                        invalid_numeric = True
                        break
                if invalid_numeric:
                    continue

                valid_records += 1

            if valid_records == 0:
                logger.error(f"No valid {data_type} records found")
                return False

            logger.info(f"Validated {valid_records}/{len(data)} {data_type} records")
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
