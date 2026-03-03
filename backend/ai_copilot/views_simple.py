"""
Simple AI Copilot Views - Working Version
"""
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from api.mongo import get_db

class SimpleCopilotView(APIView):
    """Simple AI Copilot using MongoDB only"""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get copilot sessions from MongoDB"""
        try:
            db = get_db()
            if db is None:
                return Response({
                    'sessions': [],
                    'total': 0,
                    'message': 'Database temporarily unavailable'
                })
            
            # Get sessions from MongoDB
            sessions = list(db.copilot_sessions.find().sort('created_at', -1).limit(50))
            
            # Convert ObjectId to string and format dates
            for session in sessions:
                session['_id'] = str(session['_id'])
                if 'created_at' in session and hasattr(session['created_at'], 'isoformat'):
                    session['created_at'] = session['created_at'].isoformat()
            
            return Response({
                'sessions': sessions,
                'total': len(sessions)
            })
            
        except Exception as e:
            return Response({
                'error': 'Failed to fetch sessions',
                'message': str(e),
                'sessions': []
            }, status=500)
    
    def post(self, request):
        """Process copilot query with MongoDB storage"""
        try:
            data = json.loads(request.body)
            query = data.get('query', '').strip()
            session_id = data.get('session_id')
            
            if not query:
                return Response({
                    'error': 'Query is required',
                    'response': 'Please provide a question or request.'
                }, status=400)
            
            # Initialize AI Copilot
            from ai_services.ai_copilot import SupplyChainAICopilot, initialize_knowledge_base
            
            copilot = SupplyChainAICopilot()
            knowledge_base = initialize_knowledge_base()
            copilot.load_knowledge_base(knowledge_base)
            
            # Generate response
            response = copilot.generate_response(query)
            
            # Store in MongoDB
            db = get_db()
            print(f"DEBUG: DB connection: {db is not None}")
            if db is not None:
                # Get or create session
                if session_id:
                    session = db.copilot_sessions.find_one({'session_id': session_id})
                else:
                    session_id = str(uuid.uuid4())
                    session = {
                        'session_id': session_id,
                        'title': f'Chat {datetime.now().strftime("%Y%m%d_%H%M%S")}',
                        'created_at': datetime.now(),
                        'updated_at': datetime.now()
                    }
                    db.copilot_sessions.insert_one(session)
                
                # Add messages
                user_message = {
                    'session_id': session_id,
                    'role': 'user',
                    'content': query,
                    'timestamp': datetime.now(),
                    'created_at': datetime.now()
                }
                
                assistant_message = {
                    'session_id': session_id,
                    'role': 'assistant',
                    'content': response.get('response', 'I understand your request.'),
                    'timestamp': datetime.now(),
                    'sources': response.get('sources', []),
                    'confidence': response.get('confidence', 0.8),
                    'created_at': datetime.now()
                }
                
                db.copilot_messages.insert_one(user_message)
                db.copilot_messages.insert_one(assistant_message)
                
                # Update session
                db.copilot_sessions.update_one(
                    {'session_id': session_id},
                    {'$set': {'updated_at': datetime.now()}}
                )
            
            return Response({
                'response': response.get('response', 'I understand your request.'),
                'sources': response.get('sources', []),
                'confidence': response.get('confidence', 0.8),
                'session_id': session_id or 'default_session',
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            print(f"DEBUG: Exception in copilot: {e}")
            return Response({
                'error': 'Failed to process request',
                'message': str(e),
                'response': 'I apologize, but I encountered an error processing your request.'
            }, status=500)

class SimpleCopilotExportView(APIView):
    """Simple Export using MongoDB only"""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Export copilot session from MongoDB"""
        try:
            data = json.loads(request.body)
            session_id = data.get('session_id')
            
            if not session_id:
                return Response({
                    'error': 'Session ID is required',
                    'message': 'Please provide a session ID to export.'
                }, status=400)
            
            db = get_db()
            if db is None:
                return Response({
                    'error': 'Database unavailable',
                    'message': 'Cannot export conversations at this time.'
                }, status=503)
            
            # Get session and messages
            session = db.copilot_sessions.find_one({'session_id': session_id})
            if not session:
                return Response({
                    'error': 'Session not found',
                    'message': 'The specified session does not exist.'
                }, status=404)
            
            messages = list(db.copilot_messages.find({'session_id': session_id}).sort('timestamp', 1))
            
            # Format for export
            export_data = {
                'session': {
                    'session_id': session_id,
                    'title': session.get('title', 'Untitled Chat'),
                    'created_at': session.get('created_at').isoformat() if session.get('created_at') else None,
                    'updated_at': session.get('updated_at').isoformat() if session.get('updated_at') else None,
                },
                'messages': [],
                'export_metadata': {
                    'exported_at': datetime.now().isoformat(),
                    'total_messages': len(messages),
                    'export_format': 'json'
                }
            }
            
            for msg in messages:
                msg_data = {
                    'id': str(msg.get('_id', '')),
                    'role': msg.get('role', ''),
                    'content': msg.get('content', ''),
                    'timestamp': msg.get('timestamp').isoformat() if msg.get('timestamp') else None,
                    'sources': msg.get('sources', []),
                    'confidence': msg.get('confidence', 0.0)
                }
                export_data['messages'].append(msg_data)
            
            return Response(export_data)
            
        except Exception as e:
            return Response({
                'error': 'Export failed',
                'message': str(e)
            }, status=500)

class SimpleCopilotHealthView(APIView):
    """Health check for simple copilot service"""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Check copilot service health"""
        try:
            # Test AI Copilot import
            from ai_services.ai_copilot import SupplyChainAICopilot
            
            # Test database connection
            db = get_db()
            db_healthy = db is not None
            
            # Test AI service
            ai_service_healthy = True
            try:
                copilot = SupplyChainAICopilot()
                # Simple test
                test_response = copilot.generate_response("Hello")
                ai_service_healthy = bool(test_response)
            except:
                ai_service_healthy = False
            
            return Response({
                'status': 'healthy' if db_healthy and ai_service_healthy else 'degraded',
                'services': {
                    'database': 'online' if db_healthy else 'offline',
                    'ai_copilot': 'online' if ai_service_healthy else 'offline',
                    'session_management': 'online' if db_healthy else 'offline',
                    'export': 'online' if db_healthy else 'offline'
                },
                'timestamp': datetime.now().isoformat(),
                'version': '2.0.0'
            })
            
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }, status=500)
