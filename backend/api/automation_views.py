"""
Automated Excel Import and AI Processing Views
Handles large file processing, historical data analysis, and anomaly detection
"""
import os
import uuid
import asyncio
from datetime import datetime, timedelta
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
import json
from .mongo import get_mongo_client

# Background task storage (in production, use Celery or Redis)
background_tasks = {}

@extend_schema(
    summary="Automated Excel Import with AI Processing",
    description="Upload large Excel files for automated processing, historical data analysis, and anomaly detection. This endpoint handles large files asynchronously and provides real-time progress updates.",
    request={
        'multipart/form-data': {
            'file': OpenApiTypes.BINARY,
            'auto_analyze': {'type': 'boolean', 'default': True},
            'detect_anomalies': {'type': 'boolean', 'default': True},
            'generate_forecasts': {'type': 'boolean', 'default': True}
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'task_id': {'type': 'string'},
                'status': {'type': 'string'},
                'message': {'type': 'string'}
            }
        }
    },
    tags=['Automation']
)
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def automated_excel_import(request):
    """
    Automated Excel import with AI processing for large files
    
    POST /api/automation/import-excel/
    Content-Type: multipart/form-data
    
    Body:
    - file: Excel file (.xlsx)
    - auto_analyze: boolean (default: true)
    - detect_anomalies: boolean (default: true)
    - generate_forecasts: boolean (default: true)
    
    Returns:
    - Task ID for tracking progress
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
    
    # Get processing options
    auto_analyze = request.data.get('auto_analyze', 'true').lower() == 'true'
    detect_anomalies = request.data.get('detect_anomalies', 'true').lower() == 'true'
    generate_forecasts = request.data.get('generate_forecasts', 'true').lower() == 'true'
    
    # Create task ID
    task_id = str(uuid.uuid4())
    
    # Initialize task
    background_tasks[task_id] = {
        'status': 'queued',
        'progress': 0,
        'message': 'Task queued for processing',
        'started_at': datetime.utcnow(),
        'file_name': file.name,
        'file_size': file.size,
        'options': {
            'auto_analyze': auto_analyze,
            'detect_anomalies': detect_anomalies,
            'generate_forecasts': generate_forecasts
        },
        'results': {},
        'errors': []
    }
    
    # Read file content before starting background thread
    file_content = file.read()
    file.seek(0)  # Reset file pointer
    
    # Start background processing (simplified for demo)
    import threading
    thread = threading.Thread(
        target=process_excel_file_background, 
        args=(task_id, file_content, file.name, auto_analyze, detect_anomalies, generate_forecasts)
    )
    thread.daemon = True
    thread.start()
    
    return Response({
        'task_id': task_id,
        'status': 'queued',
        'message': 'File queued for automated processing'
    }, status=status.HTTP_200_OK)


def process_excel_file_background(task_id, file_content, file_name, auto_analyze, detect_anomalies, generate_forecasts):
    """
    Background thread function to process Excel file with AI analysis
    """
    try:
        # Update task status
        background_tasks[task_id]['status'] = 'processing'
        background_tasks[task_id]['message'] = 'Reading Excel file...'
        background_tasks[task_id]['progress'] = 10
        
        # Read Excel file from content
        import io
        excel_file = pd.ExcelFile(io.BytesIO(file_content), engine='openpyxl')
        sheet_names = excel_file.sheet_names
        
        background_tasks[task_id]['message'] = f'Found {len(sheet_names)} sheets to process'
        background_tasks[task_id]['progress'] = 20
        
        # MongoDB connection
        uri = os.getenv("MONGO_URI", "").strip()
        if uri and "://" not in uri:
            uri = f"mongodb://{uri}"
        db_name = os.getenv("MONGO_DB_NAME", "supplymind_db")
        
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        db = client[db_name]
        
        # Collection mapping
        COLLECTION_MAPPING = {
            'Inventory': 'inventory',
            'Orders': 'orders', 
            'Risk Analytics': 'risk_analytics'
        }
        
        imported_counts = {}
        errors = []
        processed_data = {}
        
        # Process each sheet
        total_sheets = len(sheet_names)
        for i, sheet_name in enumerate(sheet_names):
            try:
                # Update progress
                progress = 20 + (i * 40 // total_sheets)
                background_tasks[task_id]['progress'] = progress
                background_tasks[task_id]['message'] = f'Processing sheet: {sheet_name}'
                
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
                df = df.dropna(how='all')
                df = df.fillna('')
                
                # Convert DataFrame to list of dictionaries
                records = []
                for index, row in df.iterrows():
                    record = row.to_dict()
                    record.update({
                        'import_id': str(uuid.uuid4()),
                        'import_timestamp': datetime.utcnow(),
                        'import_source': 'automated_excel_upload',
                        'sheet_name': sheet_name,
                        'task_id': task_id,
                        'batch_id': str(uuid.uuid4())
                    })
                    records.append(record)
                
                # Store processed data for AI analysis
                processed_data[collection_name] = records
                
                # Insert into MongoDB
                collection = db[collection_name]
                if records:
                    result = collection.insert_many(records)
                    imported_counts[collection_name] = len(result.inserted_ids)
                    
                    # Update historical data for AI models
                    if auto_analyze:
                        update_historical_data(db, collection_name, records)
                    
            except Exception as sheet_error:
                errors.append(f"Error processing sheet '{sheet_name}': {str(sheet_error)}")
                continue
        
        background_tasks[task_id]['progress'] = 70
        background_tasks[task_id]['message'] = 'Data import completed, starting AI analysis...'
        
        # AI Processing
        ai_results = {}
        if auto_analyze:
            background_tasks[task_id]['progress'] = 75
            background_tasks[task_id]['message'] = 'Performing data analysis...'
            
            ai_results['data_analysis'] = perform_data_analysis(db, processed_data)
        
        if detect_anomalies:
            background_tasks[task_id]['progress'] = 85
            background_tasks[task_id]['message'] = 'Detecting anomalies...'
            
            ai_results['anomaly_detection'] = detect_anomalies_in_data(db, processed_data)
        
        if generate_forecasts:
            background_tasks[task_id]['progress'] = 90
            background_tasks[task_id]['message'] = 'Generating forecasts...'
            
            ai_results['forecasts'] = generate_demand_forecasts(db, processed_data)
        
        client.close()
        
        # Complete task
        background_tasks[task_id]['status'] = 'completed'
        background_tasks[task_id]['progress'] = 100
        background_tasks[task_id]['message'] = 'Automated processing completed successfully'
        background_tasks[task_id]['results'] = {
            'imported': imported_counts,
            'ai_results': ai_results,
            'processed_sheets': sheet_names,
            'completed_at': datetime.utcnow().isoformat()
        }
        background_tasks[task_id]['errors'] = errors
        
    except Exception as e:
        background_tasks[task_id]['status'] = 'error'
        background_tasks[task_id]['message'] = f'Processing failed: {str(e)}'
        background_tasks[task_id]['errors'].append(str(e))


@extend_schema(
    summary="Get Automated Import Status",
    description="Get the real-time status of automated Excel import tasks and AI processing progress.",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'task_id': {'type': 'string'},
                'status': {'type': 'string'},
                'progress': {'type': 'integer'},
                'message': {'type': 'string'},
                'results': {'type': 'object'},
                'errors': {'type': 'array'}
            }
        }
    },
    tags=['Automation']
)
@api_view(['GET'])
def get_automation_status(request, task_id):
    """
    Get status of automated import task
    
    GET /api/automation/status/{task_id}/
    
    Returns:
    - Real-time task status and progress
    """
    
    if task_id not in background_tasks:
        return Response({
            'status': 'error',
            'error': 'Task not found',
            'errors': [f'Task ID {task_id} not found']
        }, status=status.HTTP_404_NOT_FOUND)
    
    task = background_tasks[task_id]
    
    return Response({
        'task_id': task_id,
        'status': task['status'],
        'progress': task['progress'],
        'message': task['message'],
        'file_name': task['file_name'],
        'file_size': task['file_size'],
        'options': task['options'],
        'started_at': task['started_at'].isoformat(),
        'results': task.get('results', {}),
        'errors': task['errors']
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="List All Automation Tasks",
    description="Get a list of all automated import tasks with their status.",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'tasks': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'task_id': {'type': 'string'},
                            'status': {'type': 'string'},
                            'progress': {'type': 'integer'},
                            'message': {'type': 'string'},
                            'file_name': {'type': 'string'},
                            'started_at': {'type': 'string'}
                        }
                    }
                }
            }
        }
    },
    tags=['Automation']
)
@api_view(['GET'])
def list_automation_tasks(request):
    """
    List all automation tasks
    
    GET /api/automation/tasks/
    
    Returns:
    - List of all tasks with basic info
    """
    
    tasks = []
    for task_id, task_data in background_tasks.items():
        tasks.append({
            'task_id': task_id,
            'status': task_data['status'],
            'progress': task_data['progress'],
            'message': task_data['message'],
            'file_name': task_data['file_name'],
            'file_size': task_data['file_size'],
            'started_at': task_data['started_at'].isoformat(),
            'options': task_data['options']
        })
    
    # Sort by start time (newest first)
    tasks.sort(key=lambda x: x['started_at'], reverse=True)
    
    return Response({
        'tasks': tasks,
        'total_tasks': len(tasks)
    }, status=status.HTTP_200_OK)


# AI Processing Functions

def update_historical_data(db, collection_name, records):
    """
    Update historical data for AI model training
    """
    try:
        # Store in historical collection
        historical_collection = db[f'{collection_name}_historical']
        
        # Add historical metadata
        for record in records:
            record['historical_timestamp'] = datetime.utcnow()
            record['data_type'] = 'imported'
        
        if records:
            historical_collection.insert_many(records)
        
        return True
    except Exception as e:
        print(f"Error updating historical data: {e}")
        return False


def perform_data_analysis(db, processed_data):
    """
    Perform comprehensive data analysis
    """
    analysis_results = {}
    
    for collection_name, records in processed_data.items():
        if not records:
            continue
        
        try:
            df = pd.DataFrame(records)
            
            # Basic statistics
            analysis_results[collection_name] = {
                'total_records': len(records),
                'date_range': {
                    'start': df.get('import_timestamp', pd.Series([datetime.utcnow()])).min().isoformat(),
                    'end': df.get('import_timestamp', pd.Series([datetime.utcnow()])).max().isoformat()
                },
                'data_quality': {
                    'missing_values': df.isnull().sum().to_dict(),
                    'duplicate_records': df.duplicated().sum()
                },
                'summary_stats': {}
            }
            
            # Collection-specific analysis
            if collection_name == 'inventory':
                if 'price' in df.columns:
                    analysis_results[collection_name]['summary_stats']['price_stats'] = {
                        'mean': float(df['price'].mean()),
                        'median': float(df['price'].median()),
                        'std': float(df['price'].std()),
                        'min': float(df['price'].min()),
                        'max': float(df['price'].max())
                    }
                if 'quantity' in df.columns:
                    analysis_results[collection_name]['summary_stats']['quantity_stats'] = {
                        'total': int(df['quantity'].sum()),
                        'avg': float(df['quantity'].mean()),
                        'low_stock': int(df[df['quantity'] < 10].shape[0])
                    }
            
            elif collection_name == 'orders':
                if 'total_amount' in df.columns:
                    analysis_results[collection_name]['summary_stats']['order_stats'] = {
                        'total_revenue': float(df['total_amount'].sum()),
                        'avg_order_value': float(df['total_amount'].mean()),
                        'order_count': len(df)
                    }
            
            elif collection_name == 'risk_analytics':
                if 'severity' in df.columns:
                    severity_counts = df['severity'].value_counts().to_dict()
                    analysis_results[collection_name]['summary_stats']['risk_distribution'] = severity_counts
                if 'impact_score' in df.columns:
                    analysis_results[collection_name]['summary_stats']['avg_impact_score'] = float(df['impact_score'].mean())
        
        except Exception as e:
            analysis_results[collection_name] = {'error': str(e)}
    
    return analysis_results


def detect_anomalies_in_data(db, processed_data):
    """
    Detect anomalies in imported data
    """
    anomaly_results = {}
    
    for collection_name, records in processed_data.items():
        if not records:
            continue
        
        try:
            df = pd.DataFrame(records)
            anomalies = []
            
            # Collection-specific anomaly detection
            if collection_name == 'inventory':
                if 'price' in df.columns:
                    # Price anomalies (outliers)
                    Q1 = df['price'].quantile(0.25)
                    Q3 = df['price'].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    price_anomalies = df[(df['price'] < lower_bound) | (df['price'] > upper_bound)]
                    for _, row in price_anomalies.iterrows():
                        anomalies.append({
                            'type': 'price_outlier',
                            'item': row.get('name', 'Unknown'),
                            'value': float(row['price']),
                            'expected_range': [float(lower_bound), float(upper_bound)],
                            'severity': 'medium'
                        })
                
                if 'quantity' in df.columns:
                    # Low stock anomalies
                    low_stock = df[df['quantity'] < 5]
                    for _, row in low_stock.iterrows():
                        anomalies.append({
                            'type': 'low_stock',
                            'item': row.get('name', 'Unknown'),
                            'quantity': int(row['quantity']),
                            'severity': 'high'
                        })
            
            elif collection_name == 'orders':
                if 'total_amount' in df.columns:
                    # High value order anomalies
                    high_value_threshold = df['total_amount'].quantile(0.95)
                    high_orders = df[df['total_amount'] > high_value_threshold]
                    for _, row in high_orders.iterrows():
                        anomalies.append({
                            'type': 'high_value_order',
                            'order_number': row.get('order_number', 'Unknown'),
                            'amount': float(row['total_amount']),
                            'severity': 'medium'
                        })
            
            elif collection_name == 'risk_analytics':
                if 'impact_score' in df.columns:
                    # High impact risks
                    high_risks = df[df['impact_score'] > 8]
                    for _, row in high_risks.iterrows():
                        anomalies.append({
                            'type': 'high_impact_risk',
                            'title': row.get('title', 'Unknown'),
                            'impact_score': float(row['impact_score']),
                            'severity': 'critical'
                        })
            
            anomaly_results[collection_name] = {
                'anomaly_count': len(anomalies),
                'anomalies': anomalies[:10],  # Limit to top 10
                'anomaly_rate': len(anomalies) / len(records) if records else 0
            }
        
        except Exception as e:
            anomaly_results[collection_name] = {'error': str(e)}
    
    return anomaly_results


def generate_demand_forecasts(db, processed_data):
    """
    Generate demand forecasts based on historical data
    """
    forecast_results = {}
    
    try:
        # Get historical data for forecasting
        for collection_name in ['inventory', 'orders']:
            historical_collection = db[f'{collection_name}_historical']
            
            # Get last 30 days of data
            cutoff_date = datetime.utcnow() - timedelta(days=30)
            historical_data = list(historical_collection.find({
                'import_timestamp': {'$gte': cutoff_date}
            }))
            
            if historical_data:
                df = pd.DataFrame(historical_data)
                
                # Simple forecasting based on trends
                forecast_results[collection_name] = {
                    'forecast_period': '30 days',
                    'data_points': len(historical_data),
                    'trend': 'stable',  # Simplified - would use ML in production
                    'confidence': 0.85,
                    'next_month_prediction': {
                        'expected_volume': len(historical_data) * 1.1,  # Simple 10% growth assumption
                        'risk_factors': ['seasonal_demand', 'market_conditions']
                    }
                }
            else:
                forecast_results[collection_name] = {
                    'message': 'Insufficient historical data for forecasting',
                    'min_data_required': 30
                }
    
    except Exception as e:
        forecast_results = {'error': str(e)}
    
    return forecast_results
