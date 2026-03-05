"""
MongoDB models for dynamic anomaly detection data
"""

from datetime import datetime, timedelta
import random
from typing import List, Dict, Any
from api.mongo import get_db


class AnomalyDataManager:
    """Manager for anomaly detection data stored in MongoDB"""

    def __init__(self):
        self.db = get_db()
        self.anomalies_collection = self.db.anomalies
        self.notifications_collection = self.db.anomaly_notifications

    def initialize_collections(self):
        """Initialize collections with sample anomaly data if empty"""
        if self.anomalies_collection.count_documents({}) == 0:
            self._seed_anomaly_data()
        if self.notifications_collection.count_documents({}) == 0:
            self._seed_notifications()

    def _seed_anomaly_data(self):
        """Seed anomaly data with various types of supply chain anomalies"""
        now = datetime.now()

        # Define different types of anomalies
        anomaly_types = [
            "performance_anomaly",
            "demand_spike",
            "inventory_shortage",
            "supplier_delay",
            "price_volatility",
            "logistics_disruption",
            "quality_issue"
        ]

        severities = ["low", "medium", "high", "critical"]
        confidence_levels = ["LOW", "MEDIUM", "HIGH", "VERY_HIGH"]

        # Generate anomalies for the past 30 days
        anomalies = []
        for i in range(150):  # Generate 150 anomalies
            timestamp = now - timedelta(days=random.randint(0, 30),
                                      hours=random.randint(0, 23),
                                      minutes=random.randint(0, 59))

            anomaly_type = random.choice(anomaly_types)
            severity = random.choices(severities, weights=[0.4, 0.3, 0.2, 0.1])[0]
            confidence = random.choices(confidence_levels, weights=[0.2, 0.3, 0.3, 0.2])[0]

            # Create anomaly based on type
            anomaly = self._generate_anomaly(anomaly_type, severity, confidence, timestamp)
            anomalies.append(anomaly)

        # Insert all anomalies
        if anomalies:
            self.anomalies_collection.insert_many(anomalies)

    def _generate_anomaly(self, anomaly_type: str, severity: str, confidence: str, timestamp: datetime) -> Dict:
        """Generate a realistic anomaly based on type"""
        anomaly_templates = {
            "performance_anomaly": {
                "title": "Performance Anomaly Detected",
                "description": "Unusual performance metrics detected in supplier delivery",
                "feature_name": "delivery_performance",
                "entity_type": "supplier",
                "entity_id": f"SUP{random.randint(100, 999)}"
            },
            "demand_spike": {
                "title": "Demand Spike Alert",
                "description": "Unexpected increase in product demand",
                "feature_name": "demand_forecast",
                "entity_type": "product",
                "entity_id": f"PROD{random.randint(1000, 9999)}"
            },
            "inventory_shortage": {
                "title": "Inventory Shortage Risk",
                "description": "Critical inventory levels detected",
                "feature_name": "inventory_level",
                "entity_type": "product",
                "entity_id": f"PROD{random.randint(1000, 9999)}"
            },
            "supplier_delay": {
                "title": "Supplier Delay Alert",
                "description": "Supplier delivery delay detected",
                "feature_name": "delivery_time",
                "entity_type": "supplier",
                "entity_id": f"SUP{random.randint(100, 999)}"
            },
            "price_volatility": {
                "title": "Price Volatility Detected",
                "description": "Unusual price fluctuations observed",
                "feature_name": "price_variance",
                "entity_type": "product",
                "entity_id": f"PROD{random.randint(1000, 9999)}"
            },
            "logistics_disruption": {
                "title": "Logistics Disruption",
                "description": "Shipping route disruption detected",
                "feature_name": "shipping_delay",
                "entity_type": "logistics",
                "entity_id": f"SHIP{random.randint(10000, 99999)}"
            },
            "quality_issue": {
                "title": "Quality Issue Detected",
                "description": "Product quality deviation from standards",
                "feature_name": "quality_score",
                "entity_type": "product",
                "entity_id": f"PROD{random.randint(1000, 9999)}"
            }
        }

        template = anomaly_templates.get(anomaly_type, anomaly_templates["performance_anomaly"])

        # Calculate confidence score based on confidence level
        confidence_scores = {"LOW": 0.3, "MEDIUM": 0.6, "HIGH": 0.8, "VERY_HIGH": 0.95}
        confidence_score = confidence_scores.get(confidence, 0.5)

        # Generate realistic values
        value = random.uniform(10, 1000)
        threshold = value * random.uniform(0.8, 1.5)

        return {
            "anomaly_type": anomaly_type,
            "title": template["title"],
            "description": template["description"],
            "severity": severity.upper(),
            "confidence_level": confidence,
            "confidence_score": confidence_score,
            "feature_name": template["feature_name"],
            "entity_type": template["entity_type"],
            "entity_id": template["entity_id"],
            "value": round(value, 2),
            "threshold": round(threshold, 2),
            "method": "statistical_outlier",
            "detected_at": timestamp.isoformat(),
            "created_at": timestamp.isoformat(),
            "updated_at": timestamp.isoformat(),
            "status": "OPEN",
            "priority_score": self._calculate_priority_score(severity, confidence_score),
            "metadata": {
                "algorithm": "isolation_forest",
                "p_value": round(random.uniform(0.001, 0.1), 4),
                "z_score": round(random.uniform(-3, 3), 2),
                "baseline_period": "30d"
            }
        }

    def _calculate_priority_score(self, severity: str, confidence: float) -> float:
        """Calculate priority score based on severity and confidence"""
        severity_scores = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
        severity_score = severity_scores.get(severity.upper(), 1)
        return round(severity_score * confidence * 10, 1)

    def _seed_notifications(self):
        """Seed notification data for anomaly alerts"""
        notifications = [
            {
                "type": "anomaly_alert",
                "title": "Critical Anomaly Detected",
                "message": "High-severity inventory shortage detected for Product PROD-1234",
                "severity": "high",
                "anomaly_id": "anom_001",
                "entity_type": "product",
                "entity_id": "PROD-1234",
                "read": False,
                "created_at": (datetime.now() - timedelta(minutes=15)).isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
            },
            {
                "type": "anomaly_alert",
                "title": "Supplier Performance Issue",
                "message": "Performance anomaly detected for Supplier SUP-567",
                "severity": "medium",
                "anomaly_id": "anom_002",
                "entity_type": "supplier",
                "entity_id": "SUP-567",
                "read": False,
                "created_at": (datetime.now() - timedelta(hours=2)).isoformat(),
                "expires_at": (datetime.now() + timedelta(hours=22)).isoformat()
            }
        ]

        if notifications:
            self.notifications_collection.insert_many(notifications)

    def get_anomaly_data(self) -> Dict[str, Any]:
        """Get comprehensive anomaly data for dashboard"""
        # Get all anomalies
        anomalies = list(self.anomalies_collection.find({}).sort("detected_at", -1))

        # Calculate statistics
        total_anomalies = len(anomalies)
        critical_count = len([a for a in anomalies if a.get("severity") == "CRITICAL"])
        high_count = len([a for a in anomalies if a.get("severity") == "HIGH"])
        medium_count = len([a for a in anomalies if a.get("severity") == "MEDIUM"])
        low_count = len([a for a in anomalies if a.get("severity") == "LOW"])

        # Calculate average confidence
        confidence_scores = [a.get("confidence_score", 0) for a in anomalies]
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0

        # Count by type
        type_counts = {}
        for anomaly in anomalies:
            anomaly_type = anomaly.get("anomaly_type", "unknown")
            type_counts[anomaly_type] = type_counts.get(anomaly_type, 0) + 1

        # Generate insights and recommendations
        insights = self._generate_insights(anomalies, type_counts)

        # Format anomalies for frontend
        formatted_anomalies = []
        for anomaly in anomalies:
            formatted_anomalies.append({
                "id": str(anomaly.get("_id")),
                "type": anomaly.get("anomaly_type", "unknown"),
                "severity": anomaly.get("severity", "LOW").lower(),
                "confidence": anomaly.get("confidence_score", 0),
                "date": anomaly.get("detected_at", anomaly.get("created_at", "")),
                "description": anomaly.get("description", ""),
                "value": anomaly.get("value"),
                "threshold": anomaly.get("threshold"),
                "method": anomaly.get("method", "unknown"),
                "metadata": anomaly.get("metadata", {}),
                "priority_rank": anomaly.get("priority_score", 0),
                "priority_score": anomaly.get("priority_score", 0)
            })

        return {
            "anomalies": formatted_anomalies,
            "summary": {
                "detection_summary": {
                    "total_anomalies": total_anomalies,
                    "by_severity": {
                        "critical": critical_count,
                        "high": high_count,
                        "medium": medium_count,
                        "low": low_count
                    },
                    "by_type": type_counts,
                    "time_period": "7d"
                },
                "insights": insights,
                "statistics": {
                    "average_confidence": avg_confidence,
                    "most_common_type": max(type_counts.keys(), key=lambda k: type_counts[k]) if type_counts else "none",
                    "recent_anomalies_7d": len([a for a in anomalies if self._is_recent(a, 7)]),
                    "critical_trend": "increasing" if critical_count > total_anomalies * 0.1 else "stable"
                }
            },
            "detection_types": {
                "demand_anomalies": type_counts.get("demand_spike", 0),
                "inventory_anomalies": type_counts.get("inventory_shortage", 0),
                "supplier_anomalies": type_counts.get("supplier_delay", 0) + type_counts.get("performance_anomaly", 0),
                "price_anomalies": type_counts.get("price_volatility", 0),
                "logistics_anomalies": type_counts.get("logistics_disruption", 0)
            },
            "lastUpdated": datetime.now().isoformat()
        }

    def _is_recent(self, anomaly: Dict, days: int) -> bool:
        """Check if anomaly is within the specified number of days"""
        try:
            detected_at = datetime.fromisoformat(anomaly.get("detected_at", "").replace("Z", "+00:00"))
            return (datetime.now() - detected_at).days <= days
        except:
            return False

    def _generate_insights(self, anomalies: List[Dict], type_counts: Dict[str, int]) -> Dict[str, Any]:
        """Generate insights and recommendations from anomaly data"""
        total_anomalies = len(anomalies)
        critical_count = len([a for a in anomalies if a.get("severity") == "CRITICAL"])
        most_common = max(type_counts.keys(), key=lambda k: type_counts[k]) if type_counts else "none"

        summary = f"Detected {total_anomalies} anomalies, {critical_count + len([a for a in anomalies if a.get('severity') == 'HIGH'])} high priority."

        key_insights = [
            f"Most common issue: {most_common.replace('_', ' ')} ({type_counts.get(most_common, 0)} occurrences)",
            f"{total_anomalies} anomalies in the last 7 days",
            f"Critical issues: {critical_count} ({(critical_count/total_anomalies*100):.1f}% of total)" if total_anomalies > 0 else "No anomalies detected"
        ]

        recommendations = [
            "Implement automated monitoring for high-frequency anomaly types",
            "Review supplier contracts for performance-based penalties",
            "Increase safety stock levels for products with inventory anomalies",
            "Set up real-time alerts for critical severity anomalies"
        ]

        return {
            "summary": summary,
            "key_insights": key_insights,
            "recommendations": recommendations
        }

    def add_anomaly(self, anomaly_data: Dict) -> str:
        """Add a new anomaly"""
        anomaly_data["created_at"] = datetime.now().isoformat()
        anomaly_data["updated_at"] = anomaly_data["created_at"]
        if not anomaly_data.get("detected_at"):
            anomaly_data["detected_at"] = anomaly_data["created_at"]

        # Calculate priority score if not provided
        if "priority_score" not in anomaly_data:
            severity = anomaly_data.get("severity", "LOW")
            confidence = anomaly_data.get("confidence_score", 0.5)
            anomaly_data["priority_score"] = self._calculate_priority_score(severity, confidence)

        result = self.anomalies_collection.insert_one(anomaly_data)

        # Create notification for high-severity anomalies
        if anomaly_data.get("severity", "").upper() in ["HIGH", "CRITICAL"]:
            self._create_notification(anomaly_data, str(result.inserted_id))

        return str(result.inserted_id)

    def _create_notification(self, anomaly: Dict, anomaly_id: str):
        """Create a notification for high-severity anomalies"""
        notification = {
            "type": "anomaly_alert",
            "title": f"{anomaly.get('severity', 'High').title()} Anomaly Detected",
            "message": anomaly.get("description", "Anomaly detected requiring attention"),
            "severity": anomaly.get("severity", "medium").lower(),
            "anomaly_id": anomaly_id,
            "entity_type": anomaly.get("entity_type", "unknown"),
            "entity_id": anomaly.get("entity_id", "unknown"),
            "read": False,
            "created_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
        }

        self.notifications_collection.insert_one(notification)

    def get_notifications(self, unread_only: bool = False) -> List[Dict]:
        """Get notifications"""
        query = {}
        if unread_only:
            query["read"] = False

        return list(self.notifications_collection.find(query).sort("created_at", -1))

    def mark_notification_read(self, notification_id: str):
        """Mark a notification as read"""
        from bson import ObjectId
        self.notifications_collection.update_one(
            {"_id": ObjectId(notification_id)},
            {"$set": {"read": True, "updated_at": datetime.now().isoformat()}}
        )

    def get_anomaly_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get anomaly statistics for the specified period"""
        start_date = datetime.now() - timedelta(days=days)

        # Get anomalies in period
        anomalies = list(self.anomalies_collection.find({
            "detected_at": {"$gte": start_date.isoformat()}
        }))

        # Calculate stats
        total = len(anomalies)
        by_severity = {}
        by_type = {}

        for anomaly in anomalies:
            severity = anomaly.get("severity", "UNKNOWN")
            anomaly_type = anomaly.get("anomaly_type", "unknown")

            by_severity[severity] = by_severity.get(severity, 0) + 1
            by_type[anomaly_type] = by_type.get(anomaly_type, 0) + 1

        return {
            "total_anomalies": total,
            "by_severity": by_severity,
            "by_type": by_type,
            "period_days": days
        }


# Global instance
anomaly_data_manager = AnomalyDataManager()
