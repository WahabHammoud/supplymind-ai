"""
Real-time Data Ingestion for Anomaly Detection
Handles live data updates and triggers anomaly detection
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from data_sources import SupplyChainDataSource
from anomaly_detection import SupplyChainAnomalyDetector
from anomaly_utils import AnomalyUtils
from api.mongo import get_db

logger = logging.getLogger(__name__)

class RealtimeAnomalyDetector:
    """Real-time anomaly detection and alerting system"""
    
    def __init__(self):
        self.data_source = SupplyChainDataSource()
        self.detector = SupplyChainAnomalyDetector()
        self.db = get_db()
        self.last_detection_time = datetime.now() - timedelta(hours=1)
        
    async def start_monitoring(self, interval_minutes: int = 60):
        """
        Start continuous monitoring for anomalies
        
        Args:
            interval_minutes: Minutes between detection runs
        """
        logger.info(f"Starting real-time anomaly monitoring with {interval_minutes} minute intervals")
        
        while True:
            try:
                await self.run_detection_cycle()
                await asyncio.sleep(interval_minutes * 60)
            except Exception as e:
                logger.error(f"Error in detection cycle: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def run_detection_cycle(self):
        """Run a complete anomaly detection cycle"""
        logger.info("Starting anomaly detection cycle")
        
        # Get current data
        demand_data = self.data_source.get_demand_data(days=7)  # Last 7 days for real-time
        inventory_data = self.data_source.get_inventory_data()
        supplier_data = self.data_source.get_supplier_data()
        price_data = self.data_source.get_price_data(days=7)
        logistics_data = self.data_source.get_logistics_data(days=7)
        
        # Validate data
        if not self._validate_data_sources(demand_data, inventory_data, supplier_data, price_data, logistics_data):
            logger.warning("Data validation failed, skipping detection cycle")
            return
        
        # Detect anomalies
        anomalies = await self._detect_all_anomalies(
            demand_data, inventory_data, supplier_data, price_data, logistics_data
        )
        
        # Process and store results
        await self._process_detection_results(anomalies)
        
        # Send alerts for critical anomalies
        await self._send_critical_alerts(anomalies)
        
        logger.info(f"Detection cycle completed. Found {len(anomalies)} anomalies")
    
    async def _detect_all_anomalies(self, demand_data, inventory_data, supplier_data, price_data, logistics_data):
        """Detect anomalies across all data sources"""
        anomalies = []
        
        # Detect demand anomalies
        if demand_data:
            demand_anomalies = self.detector.detect_demand_anomalies(demand_data)
            anomalies.extend(demand_anomalies)
        
        # Detect inventory anomalies
        if inventory_data:
            inventory_anomalies = self.detector.detect_inventory_anomalies(inventory_data)
            anomalies.extend(inventory_anomalies)
        
        # Detect supplier anomalies
        if supplier_data:
            supplier_anomalies = self.detector.detect_supplier_anomalies(supplier_data, supplier_data)
            anomalies.extend(supplier_anomalies)
        
        # Detect price anomalies
        if price_data:
            price_anomalies = self.detector.detect_price_anomalies(price_data)
            anomalies.extend(price_anomalies)
        
        # Detect logistics anomalies
        if logistics_data:
            logistics_anomalies = self.detector.detect_logistics_anomalies(logistics_data)
            anomalies.extend(logistics_anomalies)
        
        # Normalize and prioritize
        normalized_anomalies = AnomalyUtils.normalize_anomaly_data(anomalies)
        prioritized_anomalies = AnomalyUtils.prioritize_anomalies(normalized_anomalies)
        
        return prioritized_anomalies
    
    def _validate_data_sources(self, demand_data, inventory_data, supplier_data, price_data, logistics_data):
        """Validate all data sources"""
        validation_results = []
        
        validation_results.append(self.data_source.validate_data_quality(demand_data, 'demand'))
        validation_results.append(self.data_source.validate_data_quality(inventory_data, 'inventory'))
        validation_results.append(self.data_source.validate_data_quality(supplier_data, 'supplier'))
        validation_results.append(self.data_source.validate_data_quality(price_data, 'price'))
        validation_results.append(self.data_source.validate_data_quality(logistics_data, 'logistics'))
        
        return all(validation_results)
    
    async def _process_detection_results(self, anomalies):
        """Process and store detection results"""
        if not anomalies:
            return
        
        # Store in database
        if self.db:
            detection_record = {
                'created_at': datetime.now().isoformat(),
                'total_anomalies': len(anomalies),
                'anomalies': AnomalyUtils.convert_numpy_types(anomalies),
                'detection_type': 'realtime',
                'severity_breakdown': self._calculate_severity_breakdown(anomalies)
            }
            
            self.db.anomaly_detections.insert_one(detection_record)
            
            # Store individual anomalies for real-time alerts
            for anomaly in anomalies:
                anomaly['detected_at'] = datetime.now().isoformat()
                anomaly['detection_type'] = 'realtime'
                self.db.active_anomalies.update_one(
                    {'id': anomaly['id']},
                    {'$set': anomaly},
                    upsert=True
                )
    
    async def _send_critical_alerts(self, anomalies):
        """Send alerts for critical and high severity anomalies"""
        critical_anomalies = [a for a in anomalies if a['severity'] in ['critical', 'high']]
        
        if critical_anomalies:
            alert_data = {
                'timestamp': datetime.now().isoformat(),
                'alert_type': 'anomaly_detection',
                'severity': 'high',
                'anomalies': critical_anomalies[:5],  # Top 5 critical anomalies
                'total_critical': len([a for a in critical_anomalies if a['severity'] == 'critical']),
                'total_high': len([a for a in critical_anomalies if a['severity'] == 'high'])
            }
            
            # Store alert
            if self.db:
                self.db.alerts.insert_one(alert_data)
            
            # Here you could integrate with:
            # - Email notifications
            # - Slack/webhook notifications
            # - SMS alerts
            # - Push notifications
            
            logger.warning(f"🚨 CRITICAL ALERT: {len(critical_anomalies)} high-priority anomalies detected")
    
    def _calculate_severity_breakdown(self, anomalies):
        """Calculate breakdown of anomalies by severity"""
        breakdown = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        for anomaly in anomalies:
            severity = anomaly.get('severity', 'low')
            if severity in breakdown:
                breakdown[severity] += 1
        return breakdown
    
    async def trigger_inventory_alert(self, item_id: str, new_quantity: int):
        """
        Trigger immediate anomaly detection for inventory changes
        
        Args:
            item_id: ID of the inventory item
            new_quantity: New quantity level
        """
        try:
            # Get current inventory data
            inventory_data = self.data_source.get_inventory_data()
            item = next((item for item in inventory_data if item['id'] == item_id), None)
            
            if not item:
                logger.warning(f"Inventory item {item_id} not found")
                return
            
            # Check for stockout risk
            if new_quantity <= item['reorder_point']:
                anomaly = {
                    'id': f"stockout_{item_id}_{datetime.now().timestamp()}",
                    'type': 'stockout_risk',
                    'severity': 'critical' if new_quantity == 0 else 'high',
                    'confidence': 0.95,
                    'date': datetime.now().strftime('%Y-%m-%d'),
                    'description': f"Stock level critically low for {item['name']}",
                    'value': new_quantity,
                    'threshold': item['reorder_point'],
                    'method': 'realtime_inventory_monitor',
                    'metadata': {
                        'item_id': item_id,
                        'item_name': item['name'],
                        'current_stock': new_quantity,
                        'reorder_point': item['reorder_point'],
                        'trigger': 'inventory_update'
                    }
                }
                
                # Store and alert
                await self._process_detection_results([anomaly])
                await self._send_critical_alerts([anomaly])
                
                logger.critical(f"🚨 STOCKOUT ALERT: {item['name']} - {new_quantity} units remaining")
        
        except Exception as e:
            logger.error(f"Error triggering inventory alert: {e}")
    
    async def trigger_demand_spike_alert(self, demand_data: List[Dict]):
        """
        Trigger immediate detection for demand spikes
        
        Args:
            demand_data: Recent demand data
        """
        try:
            # Detect anomalies in recent demand
            anomalies = self.detector.detect_demand_anomalies(demand_data)
            
            # Filter for high confidence demand anomalies
            demand_anomalies = [
                a for a in anomalies 
                if a['type'] in ['demand_spike', 'demand_anomaly'] and a.get('confidence', 0) > 0.8
            ]
            
            if demand_anomalies:
                await self._process_detection_results(demand_anomalies)
                await self._send_critical_alerts(demand_anomalies)
                
                logger.warning(f"🚨 DEMAND SPIKE ALERT: {len(demand_anomalies)} demand anomalies detected")
        
        except Exception as e:
            logger.error(f"Error triggering demand spike alert: {e}")
    
    def get_active_anomalies(self, hours: int = 24) -> List[Dict]:
        """
        Get currently active anomalies
        
        Args:
            hours: Number of hours to look back for active anomalies
            
        Returns:
            List of active anomalies
        """
        try:
            if not self.db:
                return []
            
            cutoff_time = datetime.now() - timedelta(hours=hours)
            
            active_anomalies = list(self.db.active_anomalies.find({
                'detected_at': {'$gte': cutoff_time.isoformat()}
            }).sort('detected_at', -1))
            
            # Convert ObjectId to string for JSON serialization
            for anomaly in active_anomalies:
                if '_id' in anomaly:
                    anomaly['_id'] = str(anomaly['_id'])
            
            return active_anomalies
        
        except Exception as e:
            logger.error(f"Error getting active anomalies: {e}")
            return []
    
    def resolve_anomaly(self, anomaly_id: str, resolution_notes: str = ""):
        """
        Mark an anomaly as resolved
        
        Args:
            anomaly_id: ID of the anomaly to resolve
            resolution_notes: Notes about the resolution
        """
        try:
            if not self.db:
                return False
            
            # Update anomaly status
            result = self.db.active_anomalies.update_one(
                {'id': anomaly_id},
                {
                    '$set': {
                        'status': 'resolved',
                        'resolved_at': datetime.now().isoformat(),
                        'resolution_notes': resolution_notes
                    }
                }
            )
            
            if result.modified_count > 0:
                logger.info(f"Anomaly {anomaly_id} marked as resolved")
                return True
            else:
                logger.warning(f"Anomaly {anomaly_id} not found for resolution")
                return False
        
        except Exception as e:
            logger.error(f"Error resolving anomaly: {e}")
            return False

# Singleton instance for global access
realtime_detector = RealtimeAnomalyDetector()

# Background task runner
async def run_realtime_detection():
    """Background task for real-time anomaly detection"""
    await realtime_detector.start_monitoring(interval_minutes=60)

# Event handlers
async def on_inventory_update(item_id: str, new_quantity: int):
    """Handle inventory update events"""
    await realtime_detector.trigger_inventory_alert(item_id, new_quantity)

async def on_demand_update(demand_data: List[Dict]):
    """Handle demand update events"""
    await realtime_detector.trigger_demand_spike_alert(demand_data)
