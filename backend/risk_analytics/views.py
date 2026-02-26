from datetime import datetime, timedelta

from bson import ObjectId
from pymongo import ReturnDocument
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from api.mongo import get_db
from .serializers import (
    AnalyticsQuerySerializer,
    AnomalyDetectionSerializer,
    RiskEventSerializer,
    RiskMitigationSerializer,
    RiskScoreSerializer,
    SupplierKPISerializer,
)


def _db():
    return get_db()


def _now():
    return datetime.utcnow().isoformat()


def _oid(value):
    try:
        return ObjectId(str(value))
    except Exception:
        return None


def _doc(doc):
    if not doc:
        return None
    out = dict(doc)
    out["id"] = str(out.pop("_id"))
    return out


def _amount(value):
    try:
        return float(value or 0)
    except Exception:
        return 0.0


def _parse_dt(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


class BaseMongoViewSet(viewsets.ViewSet):
    collection_name = ""
    serializer_class = None
    search_fields = []

    def _collection(self):
        db = _db()
        if db is None:
            return None
        return db[self.collection_name]

    def _query(self, request):
        query = {}
        search = request.query_params.get("search")
        if search and self.search_fields:
            query["$or"] = [{field: {"$regex": search, "$options": "i"}} for field in self.search_fields]
        return query

    def list(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_doc(d) for d in collection.find(self._query(request)).sort("created_at", -1)]
        return Response(docs)

    def retrieve(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        obj_id = _oid(pk)
        if obj_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        found = collection.find_one({"_id": obj_id})
        if not found:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_doc(found))

    def create(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        payload["created_at"] = _now()
        payload["updated_at"] = payload["created_at"]
        if not payload.get("detected_at"):
            payload["detected_at"] = payload["created_at"]
        result = collection.insert_one(payload)
        return Response(_doc(collection.find_one({"_id": result.inserted_id})), status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        return self._update(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, partial):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        obj_id = _oid(pk)
        if obj_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.serializer_class(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        changes = dict(serializer.validated_data)
        changes["updated_at"] = _now()
        updated = collection.find_one_and_update(
            {"_id": obj_id},
            {"$set": changes},
            return_document=ReturnDocument.AFTER,
        )
        if not updated:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(_doc(updated))

    def destroy(self, request, pk=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        obj_id = _oid(pk)
        if obj_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        result = collection.delete_one({"_id": obj_id})
        if result.deleted_count == 0:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    list=extend_schema(tags=['Risk Analytics']),
    create=extend_schema(tags=['Risk Analytics']),
    retrieve=extend_schema(tags=['Risk Analytics']),
    update=extend_schema(tags=['Risk Analytics']),
    partial_update=extend_schema(tags=['Risk Analytics']),
    destroy=extend_schema(tags=['Risk Analytics']),
)
class RiskEventViewSet(BaseMongoViewSet):
    collection_name = "risk_events"
    serializer_class = RiskEventSerializer
    search_fields = ["title", "description", "risk_type", "status", "supplier_id", "order_id", "product_id"]

    @action(detail=False, methods=["post"])
    def score(self, request):
        serializer = RiskScoreSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        query = {}
        if data["entity_type"] != "global" and data.get("entity_id"):
            query[f"{data['entity_type']}_id"] = data["entity_id"]
        if data.get("risk_types"):
            query["risk_type"] = {"$in": data["risk_types"]}

        docs = list(collection.find(query))
        count = len(docs)
        avg_score = (sum(_amount(d.get("risk_score")) for d in docs) / count) if count else 0.0
        score = min(100.0, (avg_score * 10.0) + (count ** 0.5) * 5)
        return Response(
            {
                "entity_type": data["entity_type"],
                "entity_id": data.get("entity_id"),
                "score": round(score, 2),
                "avg_event_risk_score": round(avg_score, 2),
                "events_count": count,
            }
        )

    @action(detail=True, methods=["post"], url_path="calculate-score")
    def calculate_score(self, request, pk=None):
        collection = self._collection()
        obj_id = _oid(pk)
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if obj_id is None:
            return Response({"detail": "Invalid id"}, status=status.HTTP_400_BAD_REQUEST)
        event = collection.find_one({"_id": obj_id})
        if not event:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        risk_score = round(_amount(event.get("probability")) * _amount(event.get("impact_score")), 4)
        updated = collection.find_one_and_update(
            {"_id": obj_id},
            {"$set": {"risk_score": risk_score, "updated_at": _now()}},
            return_document=ReturnDocument.AFTER,
        )
        return Response(_doc(updated))

    @action(detail=False, methods=["get"])
    def recent(self, request):
        limit = int(request.query_params.get("limit", 20))
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_doc(d) for d in collection.find().sort("created_at", -1).limit(limit)]
        return Response(docs)


@extend_schema_view(
    list=extend_schema(tags=['Risk Analytics']),
    create=extend_schema(tags=['Risk Analytics']),
    retrieve=extend_schema(tags=['Risk Analytics']),
    update=extend_schema(tags=['Risk Analytics']),
    partial_update=extend_schema(tags=['Risk Analytics']),
    destroy=extend_schema(tags=['Risk Analytics']),
)
class SupplierKPIViewSet(BaseMongoViewSet):
    collection_name = "supplier_kpis"
    serializer_class = SupplierKPISerializer
    search_fields = ["supplier_id", "kpi_type", "trend"]

    @action(detail=False, methods=["get"])
    def summary(self, request):
        supplier_id = request.query_params.get("supplier_id")
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        query = {"supplier_id": supplier_id} if supplier_id else {}
        docs = list(collection.find(query).sort([("supplier_id", 1), ("kpi_type", 1), ("period_end", -1)]))
        latest = {}
        for k in docs:
            key = (k.get("supplier_id"), k.get("kpi_type"))
            if key not in latest:
                latest[key] = _doc(k)
        return Response({"items": list(latest.values())})


@extend_schema_view(
    list=extend_schema(tags=['Risk Analytics']),
    create=extend_schema(tags=['Risk Analytics']),
    retrieve=extend_schema(tags=['Risk Analytics']),
    update=extend_schema(tags=['Risk Analytics']),
    partial_update=extend_schema(tags=['Risk Analytics']),
    destroy=extend_schema(tags=['Risk Analytics']),
)
class AnomalyDetectionViewSet(BaseMongoViewSet):
    collection_name = "anomalies"
    serializer_class = AnomalyDetectionSerializer
    search_fields = ["anomaly_type", "entity_type", "entity_id", "feature_name"]

    @action(detail=False, methods=["get"])
    def critical(self, request):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [_doc(d) for d in collection.find({"confidence_level": {"$in": ["HIGH", "VERY_HIGH"]}})]
        return Response(docs)

    @action(detail=False, methods=["post"])
    def detect(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        payload["created_at"] = _now()
        payload["updated_at"] = payload["created_at"]
        if not payload.get("detected_at"):
            payload["detected_at"] = payload["created_at"]
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        res = collection.insert_one(payload)
        return Response(_doc(collection.find_one({"_id": res.inserted_id})), status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"], url_path=r"by-supplier/(?P<supplier_id>[^/.]+)")
    def by_supplier(self, request, supplier_id=None):
        collection = self._collection()
        if collection is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        docs = [
            _doc(d)
            for d in collection.find({"entity_type": "supplier", "entity_id": supplier_id}).sort("detected_at", -1)
        ]
        return Response(docs)


@extend_schema_view(
    list=extend_schema(tags=['Risk Analytics']),
    create=extend_schema(tags=['Risk Analytics']),
    retrieve=extend_schema(tags=['Risk Analytics']),
    update=extend_schema(tags=['Risk Analytics']),
    partial_update=extend_schema(tags=['Risk Analytics']),
    destroy=extend_schema(tags=['Risk Analytics']),
)
class RiskMitigationViewSet(BaseMongoViewSet):
    collection_name = "risk_mitigations"
    serializer_class = RiskMitigationSerializer
    search_fields = ["title", "description", "status", "risk_event_id", "assigned_to"]


@extend_schema_view(
    query=extend_schema(tags=['Risk Analytics']),
    dashboard=extend_schema(tags=['Risk Analytics']),
)
class AnalyticsViewSet(viewsets.ViewSet):
    def _collections(self):
        db = _db()
        if db is None:
            return None
        return {
            "risk": db["risk_events"],
            "anomaly": db["anomalies"],
            "kpi": db["supplier_kpis"],
            "mitigation": db["risk_mitigations"],
        }

    def _since(self, period):
        now = datetime.utcnow()
        mapping = {
            "7d": now - timedelta(days=7),
            "30d": now - timedelta(days=30),
            "90d": now - timedelta(days=90),
            "180d": now - timedelta(days=180),
            "365d": now - timedelta(days=365),
            "all": None,
        }
        return mapping.get(period)

    @action(detail=False, methods=["post"])
    def query(self, request):
        serializer = AnalyticsQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        p = serializer.validated_data
        cols = self._collections()
        if cols is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        risk_docs = list(cols["risk"].find())
        anomaly_docs = list(cols["anomaly"].find())
        kpi_docs = list(cols["kpi"].find())
        mitigation_docs = list(cols["mitigation"].find())

        since = self._since(p["time_period"])
        if since:
            risk_docs = [d for d in risk_docs if (_parse_dt(d.get("created_at")) and _parse_dt(d.get("created_at")) >= since)]
            anomaly_docs = [d for d in anomaly_docs if (_parse_dt(d.get("detected_at")) and _parse_dt(d.get("detected_at")) >= since)]
            kpi_docs = [d for d in kpi_docs if (_parse_dt(d.get("period_end")) and _parse_dt(d.get("period_end")) >= since)]

        if p["entity_type"] != "global" and p.get("entity_id"):
            fid = f"{p['entity_type']}_id"
            risk_docs = [d for d in risk_docs if str(d.get(fid, "")) == str(p["entity_id"])]
            anomaly_docs = [
                d
                for d in anomaly_docs
                if str(d.get("entity_type", "")) == p["entity_type"] and str(d.get("entity_id", "")) == str(p["entity_id"])
            ]
            if p["entity_type"] == "supplier":
                kpi_docs = [d for d in kpi_docs if str(d.get("supplier_id", "")) == str(p["entity_id"])]

        metric = p["metric"]
        if metric == "risk_events_count":
            by_sev = {}
            by_type = {}
            for d in risk_docs:
                by_sev[d.get("severity", "UNKNOWN")] = by_sev.get(d.get("severity", "UNKNOWN"), 0) + 1
                by_type[d.get("risk_type", "UNKNOWN")] = by_type.get(d.get("risk_type", "UNKNOWN"), 0) + 1
            return Response({"count": len(risk_docs), "by_severity": by_sev, "by_type": by_type})
        if metric == "risk_score_avg":
            avg = (sum(_amount(d.get("risk_score")) for d in risk_docs) / len(risk_docs)) if risk_docs else 0
            return Response({"avg_score": round(avg, 2)})
        if metric == "supplier_performance":
            latest = {}
            for k in sorted(kpi_docs, key=lambda x: (x.get("supplier_id", ""), x.get("kpi_type", ""), x.get("period_end", "")), reverse=True):
                key = (k.get("supplier_id"), k.get("kpi_type"))
                if key not in latest:
                    latest[key] = _doc(k)
            return Response({"items": list(latest.values())})
        if metric == "anomaly_detection_count":
            by_type = {}
            for d in anomaly_docs:
                by_type[d.get("anomaly_type", "UNKNOWN")] = by_type.get(d.get("anomaly_type", "UNKNOWN"), 0) + 1
            return Response({"count": len(anomaly_docs), "by_type": by_type})
        if metric == "mitigation_effectiveness":
            total = len(mitigation_docs)
            completed = sum(1 for d in mitigation_docs if d.get("status") == "COMPLETED")
            avg_eff = (sum(_amount(d.get("effectiveness_score")) for d in mitigation_docs if d.get("effectiveness_score") is not None) / len([d for d in mitigation_docs if d.get("effectiveness_score") is not None])) if any(d.get("effectiveness_score") is not None for d in mitigation_docs) else 0
            return Response(
                {
                    "total": total,
                    "completed": completed,
                    "completion_rate": round((completed / total) * 100, 2) if total else 0,
                    "avg_effectiveness": round(avg_eff, 2),
                }
            )
        if metric == "trend_analysis":
            agg = p["aggregation"]
            delta_days = {"day": 1, "week": 7, "month": 30, "quarter": 90}[agg]
            now = datetime.utcnow()
            start = since or (now - timedelta(days=180))
            buckets = []
            d = start
            while d <= now:
                nd = d + timedelta(days=delta_days)
                re = sum(1 for x in risk_docs if (_parse_dt(x.get("created_at")) and d <= _parse_dt(x.get("created_at")) < nd))
                an = sum(1 for x in anomaly_docs if (_parse_dt(x.get("detected_at")) and d <= _parse_dt(x.get("detected_at")) < nd))
                buckets.append({"start": d.isoformat(), "end": nd.isoformat(), "risk_events": re, "anomalies": an})
                d = nd
            return Response({"buckets": buckets})
        if metric == "risk_distribution":
            bins = {"0-2": 0, "2-4": 0, "4-6": 0, "6-8": 0, "8-10": 0}
            for d in risk_docs:
                rs = _amount(d.get("risk_score"))
                if rs < 2:
                    bins["0-2"] += 1
                elif rs < 4:
                    bins["2-4"] += 1
                elif rs < 6:
                    bins["4-6"] += 1
                elif rs < 8:
                    bins["6-8"] += 1
                else:
                    bins["8-10"] += 1
            return Response({"bins": bins})

        return Response({"detail": "Unknown metric"}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        cols = self._collections()
        if cols is None:
            return Response({"detail": "MongoDB not configured"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        risk_docs = list(cols["risk"].find())
        anomaly_docs = list(cols["anomaly"].find())
        mitigation_docs = list(cols["mitigation"].find())
        kpi_docs = list(cols["kpi"].find())

        total_risk = len(risk_docs)
        high_sev = sum(1 for d in risk_docs if d.get("severity") in ["HIGH", "CRITICAL"])
        critical_anom = sum(1 for d in anomaly_docs if d.get("confidence_level") in ["HIGH", "VERY_HIGH"])
        active_mit = sum(1 for d in mitigation_docs if d.get("status") not in ["COMPLETED", "CANCELLED", "CLOSED"])
        avg_risk = round(sum(_amount(d.get("risk_score")) for d in risk_docs) / total_risk, 2) if total_risk else 0.0

        recent_events = [_doc(d) for d in sorted(risk_docs, key=lambda x: x.get("created_at", ""), reverse=True)[:10]]

        supplier_scores = {}
        for d in risk_docs:
            sid = d.get("supplier_id")
            if not sid:
                continue
            supplier_scores.setdefault(sid, []).append(_amount(d.get("risk_score")))
        top_suppliers = sorted(
            supplier_scores.keys(),
            key=lambda k: sum(supplier_scores[k]) / len(supplier_scores[k]) if supplier_scores[k] else 0,
            reverse=True,
        )[:5]

        now = datetime.utcnow()
        last_30 = now - timedelta(days=30)
        recent_kpis = [k for k in kpi_docs if (_parse_dt(k.get("period_end")) and _parse_dt(k.get("period_end")) >= last_30)]

        return Response(
            {
                "total_risk_events": total_risk,
                "high_severity_events": high_sev,
                "critical_anomalies": critical_anom,
                "active_mitigations": active_mit,
                "avg_risk_score": avg_risk,
                "risk_trend": "up" if high_sev > (total_risk * 0.2) else "stable",
                "top_risk_suppliers": top_suppliers,
                "recent_events": recent_events,
                "kpi_summary": {"count": len(recent_kpis)},
            }
        )
