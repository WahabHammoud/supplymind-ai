"""
Excel Import Views for SupplyMind AI
Handles Excel file uploads and data import to MongoDB collections
"""
import os
import uuid
from datetime import datetime
from django.conf import settings
from django.http import JsonResponse
from django.core.files.uploadedfile import UploadedFile
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
import pandas as pd
from pymongo import MongoClient
from .mongo import get_mongo_client

# MongoDB collections mapping
COLLECTION_MAPPING = {
    'Inventory': 'inventory',
    'Orders': 'orders', 
    'Risk Analytics': 'risk_analytics'
}

@extend_schema(
    summary="Import Excel File",
    description="Upload an Excel file with multiple sheets to import data into MongoDB collections. Sheets named 'Inventory', 'Orders', and 'Risk Analytics' will be automatically routed to their respective collections.",
    request={
        'multipart/form-data': {
            'file': OpenApiTypes.BINARY
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string'},
                'imported': {
                    'type': 'object',
                    'properties': {
                        'inventory': {'type': 'integer'},
                        'orders': {'type': 'integer'},
                        'risk_analytics': {'type': 'integer'}
                    }
                },
                'errors': {
                    'type': 'array',
                    'items': {'type': 'string'}
                }
            }
        },
        400: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string'},
                'error': {'type': 'string'},
                'errors': {
                    'type': 'array',
                    'items': {'type': 'string'}
                }
            }
        }
    },
    examples=[
        OpenApiExample(
            "Successful Import",
            value={
                "status": "success",
                "imported": {
                    "inventory": 50,
                    "orders": 30,
                    "risk_analytics": 20
                },
                "errors": []
            },
            response_only=True
        ),
        OpenApiExample(
            "File Format Error",
            value={
                "status": "error",
                "error": "Invalid file format. Please upload an Excel file (.xlsx)",
                "errors": ["File must be in .xlsx format"]
            },
            response_only=True
        )
    ],
    tags=['Import']
)
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def import_excel_file(request):
    """
    Import Excel file data into MongoDB collections
    
    POST /api/import/excel/
    Content-Type: multipart/form-data
    
    Body:
    - file: Excel file (.xlsx)
    
    Returns:
    - JSON response with import summary
    """
    
    if 'file' not in request.FILES:
        return Response({
            'status': 'error',
            'error': 'No file provided',
            'errors': ['Please upload an Excel file']
        }, status=status.HTTP_400_BAD_REQUEST)
    
    file = request.FILES['file']
    
    # Validate file format
    if not file.name.endswith(('.xlsx', '.xls')):
        return Response({
            'status': 'error',
            'error': 'Invalid file format',
            'errors': ['File must be in .xlsx or .xls format']
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Validate file size (max 10MB)
    if file.size > 10 * 1024 * 1024:
        return Response({
            'status': 'error',
            'error': 'File too large',
            'errors': ['File size must be less than 10MB']
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Read Excel file
        excel_file = pd.ExcelFile(file, engine='openpyxl')
        sheet_names = excel_file.sheet_names
        
        imported_counts = {}
        errors = []
        
        # Create fresh MongoDB connection for this request
        from pymongo import MongoClient
        import os
        
        uri = os.getenv("MONGO_URI", "").strip()
        if uri and "://" not in uri:
            uri = f"mongodb://{uri}"
        db_name = os.getenv("MONGO_DB_NAME", "supplymind_db")
        
        if not uri:
            return Response({
                'status': 'error',
                'error': 'Database connection failed',
                'errors': ['MongoDB URI not configured']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        db = client[db_name]
        
        # Process each sheet
        for sheet_name in sheet_names:
            try:
                # Read sheet data
                df = pd.read_excel(excel_file, sheet_name=sheet_name, engine='openpyxl')
                
                # Skip empty sheets
                if df.empty:
                    errors.append(f"Sheet '{sheet_name}' is empty")
                    continue
                
                # Map sheet name to collection
                collection_name = COLLECTION_MAPPING.get(sheet_name)
                if not collection_name:
                    errors.append(f"Sheet '{sheet_name}' not recognized. Expected: Inventory, Orders, or Risk Analytics")
                    continue
                
                # Clean and prepare data
                df = df.dropna(how='all')  # Remove completely empty rows
                df = df.fillna('')  # Replace NaN with empty string
                
                # Convert DataFrame to list of dictionaries
                records = []
                for index, row in df.iterrows():
                    record = row.to_dict()
                    # Add metadata
                    record.update({
                        'import_id': str(uuid.uuid4()),
                        'import_timestamp': datetime.utcnow(),
                        'import_source': 'excel_upload',
                        'sheet_name': sheet_name
                    })
                    records.append(record)
                
                # Insert into MongoDB
                collection = db[collection_name]
                if records:
                    result = collection.insert_many(records)
                    imported_counts[collection_name] = len(result.inserted_ids)
                else:
                    errors.append(f"No valid records found in sheet '{sheet_name}'")
                    
            except Exception as sheet_error:
                errors.append(f"Error processing sheet '{sheet_name}': {str(sheet_error)}")
                continue
        
        # Close MongoDB connection
        # Determine overall status
        if imported_counts and not any('Error processing sheet' in error for error in errors):
            response_status = 'success'
        elif imported_counts:
            response_status = 'partial_success'
        else:
            response_status = 'error'
        
        # Close MongoDB connection
        client.close()
        
        return Response({
            'status': response_status,
            'imported': imported_counts,
            'errors': errors,
            'processed_sheets': sheet_names
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'error': 'Failed to process Excel file',
            'errors': [str(e)]
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Import Status",
    description="Get the status of recent imports and summary statistics",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string'},
                'total_imports': {'type': 'integer'},
                'last_import': {'type': 'string'},
                'collection_counts': {
                    'type': 'object',
                    'properties': {
                        'inventory': {'type': 'integer'},
                        'orders': {'type': 'integer'},
                        'risk_analytics': {'type': 'integer'}
                    }
                }
            }
        }
    },
    tags=['Import']
)
@api_view(['GET'])
def import_status(request):
    """
    Get import status and collection statistics
    
    GET /api/import/status/
    
    Returns:
    - JSON response with import statistics
    """
    
    try:
        from pymongo import MongoClient
        import os
        
        # Create fresh connection for this request
        uri = os.getenv("MONGO_URI", "").strip()
        if uri and "://" not in uri:
            uri = f"mongodb://{uri}"
        db_name = os.getenv("MONGO_DB_NAME", "supplymind_db")
        
        if not uri:
            return Response({
                'status': 'error',
                'error': 'Database connection failed',
                'errors': ['MongoDB URI not configured']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        db = client[db_name]
        
        # Get collection counts
        collection_counts = {}
        for collection_name in COLLECTION_MAPPING.values():
            collection = db[collection_name]
            count = collection.count_documents({'import_source': 'excel_upload'})
            collection_counts[collection_name] = count
        
        # Get most recent import info
        total_imports = 0
        last_import = None
        
        for collection_name in COLLECTION_MAPPING.values():
            collection = db[collection_name]
            recent_docs = collection.find(
                {'import_source': 'excel_upload'}
            ).sort('import_timestamp', -1).limit(1)
            
            for doc in recent_docs:
                if not last_import or doc['import_timestamp'] > last_import:
                    last_import = doc['import_timestamp']
                total_imports += collection.count_documents({'import_source': 'excel_upload'})
                break
        
        client.close()
        
        return Response({
            'status': 'success',
            'total_imports': total_imports,
            'last_import': last_import.isoformat() if last_import else None,
            'collection_counts': collection_counts
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'error': 'Failed to get import status',
            'errors': [str(e)]
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
