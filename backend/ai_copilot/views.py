"""
AI Copilot Views

Enhanced AI Copilot with session management and export functionality.
- Session persistence in MongoDB
- Conversation export functionality
- Real-time typing indicators
- Source citation system
- Confidence scoring

Environment:
- MONGO_URI, MONGO_DB_NAME for MongoDB connection
- OPENAI_API_KEY for enhanced AI features (optional)
"""
import os
import json
import time
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

# Optional LLM libs for embeddings only
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEFAULT_EMBED_MODEL = os.getenv("COPILOT_EMBED_MODEL", "text-embedding-3-small")

# Supabase client
from supabase import create_client, Client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# -----------------------------------------------------------------------------
# Utility: Safe vector embeddings (optional)
# -----------------------------------------------------------------------------

def get_embedding(text: str) -> Optional[List[float]]:
    """
    Return embedding vector for text. If no provider configured, return None.
    Embeddings are used ONLY for retrieval; never for generating facts.
    """
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        e = client.embeddings.create(model=DEFAULT_EMBED_MODEL, input=text)
        return e.data[0].embedding  # type: ignore
    except Exception:
        return None

# -----------------------------------------------------------------------------
# Retrieval Layer for Supply Chain
# -----------------------------------------------------------------------------
# All factual data comes from Supabase tables and SQL functions. If retrieval
# returns no evidence, responses must indicate insufficient data.

@dataclass
class RetrievalResult:
    source: str
    rows: List[Dict[str, Any]]
    query_ms: float


def run_sql(sql: str, params: Optional[Dict[str, Any]] = None) -> RetrievalResult:
    """
    Execute parameterized SQL via Supabase PostgREST RPC or raw SQL (via rest/rpc).
    Falls back to table select patterns when needed.
    """
    if not supabase:
        return RetrievalResult(source="supabase", rows=[], query_ms=0)
    start = time.time()
    # Supabase Python client does not support raw SQL directly; expect SQL encapsulated
    # in Postgres functions exposed as RPC. If plain selects are detected, try to parse
    # route to table queries. Lightweight router below handles common cases.
    rows: List[Dict[str, Any]] = []
    try:
        sql_l = sql.strip().lower()
        if sql_l.startswith("select") and " from inventory" in sql_l:
            # naive router for inventory view
            table = "inventory"
            q = supabase.table(table).select("*")
            if params and "sku" in params:
                q = q.eq("sku", params["sku"])  # type: ignore
            if params and "limit" in params:
                q = q.limit(int(params["limit"]))  # type: ignore
            data = q.execute().data
            rows = data or []
        elif sql_l.startswith("select") and " from orders" in sql_l:
            table = "orders"
            q = supabase.table(table).select("*")
            if params and "order_id" in params:
                q = q.eq("id", params["order_id"])  # type: ignore
            if params and "status" in params:
                q = q.eq("status", params["status"])  # type: ignore
            if params and "limit" in params:
                q = q.limit(int(params["limit"]))  # type: ignore
            data = q.execute().data
            rows = data or []
        elif sql_l.startswith("select") and " from risk_events" in sql_l:
            table = "risk_events"
            q = supabase.table(table).select("*")
            if params and "severity" in params:
                q = q.gte("severity", params["severity"])  # type: ignore
            if params and "since" in params:
                q = q.gte("event_time", params["since"])  # type: ignore
            data = q.execute().data
            rows = data or []
        elif sql_l.startswith("select") and " from analytics_metrics" in sql_l:
            table = "analytics_metrics"
            q = supabase.table(table).select("*")
            if params and "metric" in params:
                q = q.eq("metric", params["metric"])  # type: ignore
            if params and "since" in params:
                q = q.gte("ts", params["since"])  # type: ignore
            data = q.execute().data
            rows = data or []
        else:
            # Attempt RPC if provided
            fn = params.get("rpc") if params else None
            if fn:
                res = supabase.rpc(fn, params.get("args", {})).execute()
                rows = res.data or []
    except Exception:
        rows = []
    return RetrievalResult(source="supabase", rows=rows, query_ms=(time.time() - start) * 1000)


def vector_search(query: str, top_k: int = 8, threshold: float = 0.15) -> RetrievalResult:
    """
    Perform semantic search over embeddings table (supply_chain_embeddings) using
    cosine similarity computed in SQL (requires a Postgres function or pgvector index).
    Assumes a view or RPC 'match_embeddings' exists. If missing, returns empty.
    """
    if not supabase:
        return RetrievalResult(source="vector", rows=[], query_ms=0)
    start = time.time()
    rows: List[Dict[str, Any]] = []
    vec = get_embedding(query)
    if not vec:
        return RetrievalResult(source="vector", rows=[], query_ms=(time.time() - start) * 1000)
    try:
        # Expect a Postgres RPC: match_embeddings(query_embedding, top_k, threshold)
        payload = {
            "query_embedding": vec,
            "match_count": top_k,
            "threshold": threshold,
        }
        res = supabase.rpc("match_embeddings", payload).execute()
        rows = res.data or []
    except Exception:
        rows = []
    return RetrievalResult(source="vector", rows=rows, query_ms=(time.time() - start) * 1000)

# -----------------------------------------------------------------------------
# Response Construction with Strict Non-hallucination
# -----------------------------------------------------------------------------

def format_answer(question: str, evidences: List[RetrievalResult]) -> Dict[str, Any]:
    """
    Build an answer solely from evidence rows. If no rows, return insufficiency.
    Include citations and the exact origin tables/ids used.
    """
    total_rows = sum(len(e.rows) for e in evidences)
    if total_rows == 0:
        return {
            "answer": "Insufficient data in supply chain database to answer. Please refine your query.",
            "citations": [],
            "sources": [e.source for e in evidences],
        }

    snippets: List[str] = []
    citations: List[Dict[str, Any]] = []

    for ev in evidences:
        for row in ev.rows:
            # Create compact human-readable snippets
            key_fields = []
            for k in ["sku", "id", "order_no", "status", "quantity", "location", "metric", "value", "severity"]:
                if k in row and row[k] is not None:
                    key_fields.append(f"{k}={row[k]}")
            if key_fields:
                snippets.append("; ".join(key_fields))
            citations.append({"source": ev.source, "row": row})

    # Aggregate into answer text
    answer = "Based on Supabase data: " + "; ".join(snippets[:10])
    return {
        "answer": answer,
        "citations": citations,
        "sources": [e.source for e in evidences],
    }

# -----------------------------------------------------------------------------
# Views
# -----------------------------------------------------------------------------

class CopilotChatView(APIView):
    permission_classes = [AllowAny]

    """
    Copilot chat that ONLY answers from Supabase supply chain DB via:
    - SQL table queries: inventory, orders, risk_events, analytics_metrics
    - Vector search: supply_chain_embeddings via RPC 'match_embeddings'
    If retrieval yields nothing, returns an insufficiency message. No free-form LLM.

    Request schema:
    { "question": str, "filters": {optional}, "top_k": int? }
    Response schema:
    { "answer": str, "citations": list, "sources": list, "retrieval_ms": float }
    """

    def post(self, request):
        start = time.time()
        body = request.data or {}
        question: str = (body.get("question") or "").strip()
        filters: Dict[str, Any] = body.get("filters") or {}
        top_k: int = int(body.get("top_k") or 8)

        # Simple intent routing to supply chain domains
        intents: List[Tuple[str, str, Dict[str, Any]]] = []
        ql = question.lower()
        if any(w in ql for w in ["stock", "inventory", "sku", "warehouse", "on hand", "reorder"]):
            intents.append(("inventory", "select * from inventory", {**filters, "limit": top_k}))
        if any(w in ql for w in ["order", "fulfill", "shipment", "backorder", "eta", "delivery"]):
            intents.append(("orders", "select * from orders", {**filters, "limit": top_k}))
        if any(w in ql for w in ["risk", "disruption", "delay", "incident", "alert"]):
            intents.append(("risk_events", "select * from risk_events", {**filters}))
        if any(w in ql for w in ["kpi", "metric", "fill rate", "otif", "forecast", "trend", "analytics"]):
            intents.append(("analytics_metrics", "select * from analytics_metrics", {**filters}))

        # Always attempt vector search for semantic grounding
        evidences: List[RetrievalResult] = []
        evidences.append(vector_search(question, top_k=min(top_k, 10)))
        for domain, sql, params in intents:
            ev = run_sql(sql, params)
            ev.source = domain
            evidences.append(ev)

        answer = format_answer(question, evidences)
        total_ms = round((time.time() - start) * 1000, 2)
        answer["retrieval_ms"] = total_ms
        return Response(answer, status=status.HTTP_200_OK)


class InventoryView(APIView):
    permission_classes = [AllowAny]
    """Inventory endpoint backed strictly by Supabase inventory table."""

    def get(self, request):
        sku = request.query_params.get("sku")
        limit = int(request.query_params.get("limit") or 100)
        sql = "select * from inventory"
        params = {"sku": sku, "limit": limit}
        ev = run_sql(sql, params)
        return Response({"rows": ev.rows, "query_ms": ev.query_ms}, status=status.HTTP_200_OK)


class OrdersView(APIView):
    permission_classes = [AllowAny]
    """Orders endpoint backed strictly by Supabase orders table."""

    def get(self, request):
        order_id = request.query_params.get("order_id")
        status_f = request.query_params.get("status")
        limit = int(request.query_params.get("limit") or 100)
        sql = "select * from orders"
        params = {"order_id": order_id, "status": status_f, "limit": limit}
        ev = run_sql(sql, params)
        return Response({"rows": ev.rows, "query_ms": ev.query_ms}, status=status.HTTP_200_OK)


class RiskView(APIView):
    permission_classes = [AllowAny]
    """Risk events endpoint backed strictly by Supabase risk_events table."""

    def get(self, request):
        severity = request.query_params.get("severity")
        since = request.query_params.get("since")
        sql = "select * from risk_events"
        params = {"severity": severity, "since": since}
        ev = run_sql(sql, params)
        return Response({"rows": ev.rows, "query_ms": ev.query_ms}, status=status.HTTP_200_OK)


class AnalyticsView(APIView):
    permission_classes = [AllowAny]
    """Analytics metrics endpoint backed strictly by Supabase analytics_metrics table."""

    def get(self, request):
        metric = request.query_params.get("metric")
        since = request.query_params.get("since")
        sql = "select * from analytics_metrics"
        params = {"metric": metric, "since": since}
        ev = run_sql(sql, params)
        return Response({"rows": ev.rows, "query_ms": ev.query_ms}, status=status.HTTP_200_OK)


# -----------------------------------------------------------------------------
# Documentation block: AI data retrieval logic
# -----------------------------------------------------------------------------
"""
AI Retrieval Logic (Supply Chain Only)

1) Input Parsing
   - Extract 'question' and optional 'filters'.
   - Derive domain intents (inventory, orders, risk, analytics) via keyword routing.

2) Retrieval
   - Execute SQL table queries via Supabase for each relevant domain.
   - Perform semantic vector search via RPC 'match_embeddings' using OpenAI embeddings if available.

3) Evidence Consolidation
   - Combine rows from all retrievals; compute compact snippets for answer.

4) Strict Answering
   - If no rows found, respond with insufficiency message; NO LLM generation.
   - Otherwise, answer is a structured summary of retrieved rows with citations.

5) Safety and Scope
   - Facts must come from Supabase tables (inventory, orders, risk_events, analytics_metrics) or embeddings matches.
   - Never fabricate values; do not infer beyond rows. Include row-level citation objects.

# Simple Session Management Views
class SimpleCopilotView(APIView):
    """Simple AI Copilot using MongoDB only"""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get copilot sessions from MongoDB"""
        try:
            from api.mongo import get_db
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
            from api.mongo import get_db
            db = get_db()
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
                'session_id': session_id,
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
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
            
            from api.mongo import get_db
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
            from api.mongo import get_db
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
"""
