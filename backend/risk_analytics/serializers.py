from rest_framework import serializers


class RiskEventSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    risk_type = serializers.ChoiceField(
        choices=["SUPPLIER", "DEMAND", "LOGISTICS", "FINANCIAL", "COMPLIANCE", "OPERATIONAL", "ENVIRONMENTAL"]
    )
    severity = serializers.ChoiceField(choices=["LOW", "MEDIUM", "HIGH", "CRITICAL"])
    status = serializers.ChoiceField(
        choices=["OPEN", "INVESTIGATING", "MITIGATING", "RESOLVED", "CLOSED"],
        required=False,
        default="OPEN",
    )
    probability = serializers.FloatField(min_value=0, max_value=1)
    impact_score = serializers.FloatField(min_value=0, max_value=10)
    risk_score = serializers.FloatField(required=False)
    supplier_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    order_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    product_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    detected_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    metadata = serializers.DictField(required=False, default=dict)

    def validate(self, attrs):
        if attrs.get("risk_score") is None:
            attrs["risk_score"] = round(attrs["probability"] * attrs["impact_score"], 4)
        return attrs


class SupplierKPISerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    supplier_id = serializers.CharField()
    kpi_type = serializers.CharField(max_length=50)
    value = serializers.FloatField()
    target_value = serializers.FloatField(required=False, allow_null=True)
    unit = serializers.CharField(required=False, allow_blank=True, allow_null=True, default="%")
    period_start = serializers.CharField()
    period_end = serializers.CharField()
    performance_ratio = serializers.FloatField(required=False, allow_null=True)
    trend = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    metadata = serializers.DictField(required=False, default=dict)

    def validate(self, attrs):
        if attrs["period_start"] >= attrs["period_end"]:
            raise serializers.ValidationError("Period start must be before period end.")
        target = attrs.get("target_value")
        if target and target > 0:
            attrs["performance_ratio"] = round(attrs["value"] / target, 4)
        return attrs


class AnomalyDetectionSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    anomaly_type = serializers.CharField(max_length=50)
    confidence_level = serializers.ChoiceField(choices=["LOW", "MEDIUM", "HIGH", "VERY_HIGH"])
    confidence_score = serializers.FloatField(min_value=0, max_value=1)
    entity_type = serializers.CharField(max_length=50)
    entity_id = serializers.CharField(max_length=100)
    feature_name = serializers.CharField(max_length=100)
    actual_value = serializers.FloatField()
    expected_value = serializers.FloatField()
    deviation_percentage = serializers.FloatField()
    detected_at = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    period_start = serializers.CharField()
    period_end = serializers.CharField()
    is_investigated = serializers.BooleanField(required=False, default=False)
    investigation_notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    is_false_positive = serializers.BooleanField(required=False, default=False)
    metadata = serializers.DictField(required=False, default=dict)

    def validate(self, attrs):
        if attrs["period_start"] >= attrs["period_end"]:
            raise serializers.ValidationError("Period start must be before period end.")
        return attrs


class RiskMitigationSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    risk_event_id = serializers.CharField()
    action_type = serializers.ChoiceField(choices=["PREVENTIVE", "CORRECTIVE", "DETECTIVE", "COMPENSATING"])
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    status = serializers.ChoiceField(
        choices=["PLANNED", "IN_PROGRESS", "COMPLETED", "CANCELLED", "ON_HOLD"],
        required=False,
        default="PLANNED",
    )
    assigned_to = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    due_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    completed_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    estimated_cost = serializers.FloatField(required=False, allow_null=True)
    actual_cost = serializers.FloatField(required=False, allow_null=True)
    effectiveness_score = serializers.FloatField(required=False, allow_null=True, min_value=0, max_value=10)
    metadata = serializers.DictField(required=False, default=dict)


class RiskScoreSerializer(serializers.Serializer):
    entity_type = serializers.ChoiceField(choices=["supplier", "product", "order", "global"])
    entity_id = serializers.CharField(required=False, allow_blank=True)
    risk_types = serializers.ListField(child=serializers.CharField(), required=False, allow_empty=True)


class AnalyticsQuerySerializer(serializers.Serializer):
    metric = serializers.ChoiceField(
        choices=[
            "risk_events_count",
            "risk_score_avg",
            "supplier_performance",
            "anomaly_detection_count",
            "mitigation_effectiveness",
            "trend_analysis",
            "risk_distribution",
        ]
    )
    entity_type = serializers.ChoiceField(choices=["supplier", "product", "order", "global"], default="global")
    entity_id = serializers.CharField(required=False, allow_blank=True)
    time_period = serializers.ChoiceField(choices=["7d", "30d", "90d", "180d", "365d", "all"], default="30d")
    aggregation = serializers.ChoiceField(choices=["day", "week", "month", "quarter"], default="day")
