"""
Serializers for Excel Import Data Validation
"""
from rest_framework import serializers
from django.core.exceptions import ValidationError
import pandas as pd
from datetime import datetime


class ExcelFileUploadSerializer(serializers.Serializer):
    """
    Serializer for Excel file upload validation
    """
    file = serializers.FileField(
        required=True,
        validators=[
            serializers.FileExtensionValidator(allowed_extensions=['xlsx', 'xls'])
        ]
    )
    
    def validate_file(self, value):
        """
        Validate uploaded Excel file
        """
        # Check file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise ValidationError("File size must be less than 10MB")
        
        # Try to read the Excel file to validate format
        try:
            excel_file = pd.ExcelFile(value)
            sheet_names = excel_file.sheet_names
            
            if not sheet_names:
                raise ValidationError("Excel file contains no sheets")
                
            # Validate that at least one expected sheet exists
            expected_sheets = ['Inventory', 'Orders', 'Risk Analytics']
            valid_sheets = [sheet for sheet in sheet_names if sheet in expected_sheets]
            
            if not valid_sheets:
                raise ValidationError(
                    f"Excel file must contain at least one of these sheets: {', '.join(expected_sheets)}"
                )
                
        except Exception as e:
            if "Excel file format" in str(e):
                raise ValidationError("Invalid Excel file format")
            raise ValidationError(f"Error reading Excel file: {str(e)}")
        
        return value


class ImportResultSerializer(serializers.Serializer):
    """
    Serializer for import operation results
    """
    status = serializers.CharField()
    imported = serializers.DictField(
        child=serializers.IntegerField(),
        required=False
    )
    errors = serializers.ListField(
        child=serializers.CharField(),
        required=False
    )
    processed_sheets = serializers.ListField(
        child=serializers.CharField(),
        required=False
    )


class ImportStatusSerializer(serializers.Serializer):
    """
    Serializer for import status response
    """
    status = serializers.CharField()
    total_imports = serializers.IntegerField()
    last_import = serializers.DateTimeField(allow_null=True)
    collection_counts = serializers.DictField(
        child=serializers.IntegerField()
    )


# Data validation serializers for each collection type

class InventoryDataSerializer(serializers.Serializer):
    """
    Serializer for Inventory data validation
    """
    name = serializers.CharField(required=True, max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    sku = serializers.CharField(required=False, allow_blank=True, max_length=100)
    category_id = serializers.CharField(required=False, allow_blank=True)
    supplier_id = serializers.CharField(required=False, allow_blank=True)
    price = serializers.FloatField(required=False, min_value=0)
    cost = serializers.FloatField(required=False, min_value=0)
    weight = serializers.FloatField(required=False, min_value=0)
    quantity = serializers.IntegerField(required=False, min_value=0)
    reorder_level = serializers.IntegerField(required=False, min_value=0)
    is_active = serializers.BooleanField(required=False, default=True)
    
    def validate_price(self, value):
        """Validate price field"""
        if value is not None and value < 0:
            raise serializers.ValidationError("Price cannot be negative")
        return value
    
    def validate_cost(self, value):
        """Validate cost field"""
        if value is not None and value < 0:
            raise serializers.ValidationError("Cost cannot be negative")
        return value


class OrderDataSerializer(serializers.Serializer):
    """
    Serializer for Order data validation
    """
    order_number = serializers.CharField(required=True, max_length=100)
    customer_name = serializers.CharField(required=False, allow_blank=True)
    customer_email = serializers.EmailField(required=False, allow_blank=True)
    order_date = serializers.DateTimeField(required=False)
    delivery_date = serializers.DateTimeField(required=False)
    status = serializers.ChoiceField(
        choices=[
            'PENDING', 'CONFIRMED', 'PROCESSING', 'SHIPPED', 
            'DELIVERED', 'CANCELLED', 'RETURNED'
        ],
        required=False,
        default='PENDING'
    )
    total_amount = serializers.FloatField(required=False, min_value=0)
    items = serializers.ListField(
        child=serializers.DictField(),
        required=False
    )
    
    def validate_total_amount(self, value):
        """Validate total amount"""
        if value is not None and value < 0:
            raise serializers.ValidationError("Total amount cannot be negative")
        return value


class RiskAnalyticsDataSerializer(serializers.Serializer):
    """
    Serializer for Risk Analytics data validation
    """
    title = serializers.CharField(required=True, max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    risk_type = serializers.ChoiceField(
        choices=[
            'SUPPLIER', 'DEMAND', 'LOGISTICS', 'FINANCIAL', 
            'COMPLIANCE', 'OPERATIONAL', 'ENVIRONMENTAL'
        ],
        required=True
    )
    severity = serializers.ChoiceField(
        choices=['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'],
        required=True
    )
    status = serializers.ChoiceField(
        choices=['OPEN', 'INVESTIGATING', 'MITIGATING', 'RESOLVED', 'CLOSED'],
        required=False,
        default='OPEN'
    )
    probability = serializers.FloatField(required=True, min_value=0, max_value=1)
    impact_score = serializers.FloatField(required=True, min_value=0, max_value=10)
    supplier_id = serializers.CharField(required=False, allow_blank=True)
    detected_date = serializers.DateTimeField(required=False)
    mitigation_plan = serializers.CharField(required=False, allow_blank=True)
    
    def validate_probability(self, value):
        """Validate probability field"""
        if not 0 <= value <= 1:
            raise serializers.ValidationError("Probability must be between 0 and 1")
        return value
    
    def validate_impact_score(self, value):
        """Validate impact score field"""
        if not 0 <= value <= 10:
            raise serializers.ValidationError("Impact score must be between 0 and 10")
        return value


class ExcelDataValidator:
    """
    Utility class for validating Excel data
    """
    
    @staticmethod
    def validate_inventory_data(data_dict):
        """
        Validate inventory data using InventoryDataSerializer
        """
        serializer = InventoryDataSerializer(data=data_dict)
        if serializer.is_valid():
            return True, serializer.validated_data
        return False, serializer.errors
    
    @staticmethod
    def validate_order_data(data_dict):
        """
        Validate order data using OrderDataSerializer
        """
        serializer = OrderDataSerializer(data=data_dict)
        if serializer.is_valid():
            return True, serializer.validated_data
        return False, serializer.errors
    
    @staticmethod
    def validate_risk_analytics_data(data_dict):
        """
        Validate risk analytics data using RiskAnalyticsDataSerializer
        """
        serializer = RiskAnalyticsDataSerializer(data=data_dict)
        if serializer.is_valid():
            return True, serializer.validated_data
        return False, serializer.errors
    
    @staticmethod
    def get_validator_for_sheet(sheet_name):
        """
        Get appropriate validator for sheet name
        """
        validators = {
            'Inventory': ExcelDataValidator.validate_inventory_data,
            'Orders': ExcelDataValidator.validate_order_data,
            'Risk Analytics': ExcelDataValidator.validate_risk_analytics_data
        }
        return validators.get(sheet_name)
    
    @staticmethod
    def validate_sheet_data(sheet_name, data_list):
        """
        Validate all data in a sheet
        """
        validator = ExcelDataValidator.get_validator_for_sheet(sheet_name)
        if not validator:
            return False, f"No validator found for sheet: {sheet_name}"
        
        valid_data = []
        errors = []
        
        for index, data_dict in enumerate(data_list):
            is_valid, result = validator(data_dict)
            if is_valid:
                valid_data.append(result)
            else:
                errors.append(f"Row {index + 1}: {result}")
        
        return len(valid_data) > 0, {'valid_data': valid_data, 'errors': errors}
