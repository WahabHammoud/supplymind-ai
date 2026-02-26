#!/usr/bin/env python3
"""Import CSV dummy data into MongoDB collections used by the SupplyMind backend."""

import argparse
import csv
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from pymongo import MongoClient


DEFAULT_DB_NAME = "supplymind_db"
DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "dummy_data"


def _norm_uri(uri: str) -> str:
    uri = (uri or "").strip()
    if uri and "://" not in uri:
        return f"mongodb://{uri}"
    return uri


def _load_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _to_bool(value: Optional[str], default: bool = False) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _to_int(value: Optional[str], default: int = 0) -> int:
    try:
        return int(float(str(value).strip()))
    except Exception:
        return default


def _to_float(value: Optional[str], default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except Exception:
        return default


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _as_iso_date(value: Optional[str], fallback: str) -> str:
    if not value:
        return fallback
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    except Exception:
        return fallback


def _status_po(value: Optional[str]) -> str:
    mapping = {
        "received": "delivered",
        "confirmed": "approved",
        "submitted": "pending",
        "draft": "pending",
        "cancelled": "cancelled",
        "pending": "pending",
        "approved": "approved",
        "delivered": "delivered",
    }
    key = (value or "").strip().lower()
    return mapping.get(key, "pending")


def _status_so(value: Optional[str]) -> str:
    mapping = {
        "confirmed": "confirmed",
        "shipped": "shipped",
        "delivered": "delivered",
        "invoiced": "delivered",
        "draft": "pending",
        "submitted": "pending",
        "cancelled": "cancelled",
        "pending": "pending",
    }
    key = (value or "").strip().lower()
    return mapping.get(key, "pending")


def _risk_type(category: Optional[str]) -> str:
    key = (category or "").strip().lower()
    mapping = {
        "delivery": "LOGISTICS",
        "logistics": "LOGISTICS",
        "financial": "FINANCIAL",
        "geopolitical": "COMPLIANCE",
        "regulatory": "COMPLIANCE",
        "compliance": "COMPLIANCE",
        "environmental": "ENVIRONMENTAL",
        "demand": "DEMAND",
    }
    return mapping.get(key, "OPERATIONAL")


def _severity(value: Optional[str]) -> str:
    v = (value or "").strip().upper()
    if v in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        return v
    return "MEDIUM"


def _warehouse_from_location(location: str) -> Dict[str, str]:
    raw = (location or "").strip()
    if "-" in raw:
        warehouse_name = raw.split("-", 1)[0].strip()
        spot = raw.split("-", 1)[1].strip()
    else:
        warehouse_name = raw or "Main Warehouse"
        spot = ""
    warehouse_id = warehouse_name.lower().replace(" ", "-")
    return {
        "warehouse_id": warehouse_id,
        "warehouse_name": warehouse_name,
        "spot": spot,
    }


def build_documents(data_dir: Path) -> Dict[str, List[Dict]]:
    now = _iso_now()

    suppliers_rows = _load_csv(data_dir / "suppliers.csv")
    inv_rows = _load_csv(data_dir / "inventory_items.csv")
    po_rows = _load_csv(data_dir / "purchase_orders.csv")
    so_rows = _load_csv(data_dir / "sales_orders.csv")
    risk_rows = _load_csv(data_dir / "risk_events.csv")
    kpi_rows = _load_csv(data_dir / "supplier_kpis.csv")

    suppliers = []
    supplier_name_by_id = {}
    for row in suppliers_rows:
        sid = row.get("id", "").strip()
        name = row.get("name", "").strip()
        supplier_name_by_id[sid] = name
        suppliers.append(
            {
                "external_id": sid,
                "name": name,
                "contact_person": "",
                "email": row.get("contact_email", "").strip(),
                "phone": row.get("contact_phone", "").strip(),
                "address": row.get("address", "").strip(),
                "website": "",
                "is_active": _to_bool(row.get("active"), True),
                "created_at": row.get("created_at") or now,
                "updated_at": row.get("updated_at") or now,
                "metadata": {
                    "code": row.get("code", "").strip(),
                    "country": row.get("country", "").strip(),
                    "rating": _to_float(row.get("rating"), 0.0),
                    "tenant_id": row.get("tenant_id", "").strip(),
                },
            }
        )

    warehouses = {}
    products = {}
    inventory_items = []
    for row in inv_rows:
        warehouse_bits = _warehouse_from_location(row.get("location", ""))
        wid = warehouse_bits["warehouse_id"]
        wname = warehouse_bits["warehouse_name"]
        if wid not in warehouses:
            warehouses[wid] = {
                "external_id": wid,
                "name": wname,
                "location": wname,
                "manager_name": "",
                "manager_email": "",
                "phone": "",
                "is_active": True,
                "created_at": row.get("created_at") or now,
                "updated_at": row.get("updated_at") or now,
            }

        pid = row.get("id", "").strip()
        if pid not in products:
            products[pid] = {
                "external_id": pid,
                "name": row.get("name", "").strip(),
                "description": row.get("description", "").strip(),
                "sku": row.get("sku", "").strip(),
                "category_id": (row.get("category", "").strip().lower().replace(" ", "-") or None),
                "supplier_id": row.get("supplier_id", "").strip(),
                "price": _to_float(row.get("unit_price"), 0.0),
                "cost": _to_float(row.get("unit_cost"), 0.0),
                "weight": 0.0,
                "dimensions": {},
                "attributes": {
                    "subcategory": row.get("subcategory", "").strip(),
                    "unit_of_measure": row.get("unit_of_measure", "").strip(),
                    "lot_number": row.get("lot_number", "").strip(),
                    "expiration_date": row.get("expiration_date", "").strip(),
                },
                "is_active": True,
                "created_at": row.get("created_at") or now,
                "updated_at": row.get("updated_at") or now,
            }

        quantity = _to_int(row.get("quantity_on_hand"), 0)
        reorder_point = _to_int(row.get("reorder_point"), 0)
        reorder_qty = _to_int(row.get("reorder_quantity"), 0)

        inventory_items.append(
            {
                "external_id": pid,
                "product_id": pid,
                "product_name": row.get("name", "").strip(),
                "product_sku": row.get("sku", "").strip(),
                "warehouse_id": wid,
                "warehouse_name": wname,
                "quantity": quantity,
                "minimum_stock_level": reorder_point,
                "maximum_stock_level": reorder_point + reorder_qty,
                "reorder_point": reorder_point,
                "location_in_warehouse": warehouse_bits["spot"],
                "is_tracked": True,
                "created_at": row.get("created_at") or now,
                "updated_at": row.get("updated_at") or now,
            }
        )

    purchase_orders = []
    for row in po_rows:
        created_at = row.get("created_at") or now
        purchase_orders.append(
            {
                "external_id": row.get("id", "").strip(),
                "order_number": row.get("order_number", "").strip(),
                "supplier_id": row.get("supplier_id", "").strip(),
                "supplier_name": supplier_name_by_id.get(row.get("supplier_id", "").strip(), ""),
                "order_date": _as_iso_date(created_at, _today_iso()),
                "delivery_date": _as_iso_date(row.get("expected_receipt_at"), _as_iso_date(created_at, _today_iso())),
                "status": _status_po(row.get("status")),
                "total_amount": _to_float(row.get("total"), 0.0),
                "description": row.get("notes", "").strip(),
                "notes": row.get("notes", "").strip(),
                "items": [],
                "created_at": created_at,
                "updated_at": row.get("updated_at") or created_at,
                "metadata": {
                    "currency": row.get("currency", "").strip(),
                    "subtotal": _to_float(row.get("subtotal"), 0.0),
                    "tax": _to_float(row.get("tax"), 0.0),
                    "shipping": _to_float(row.get("shipping"), 0.0),
                    "discount": _to_float(row.get("discount"), 0.0),
                    "tenant_id": row.get("tenant_id", "").strip(),
                    "owner_user_id": row.get("owner_user_id", "").strip(),
                },
            }
        )

    sales_orders = []
    for row in so_rows:
        created_at = row.get("created_at") or now
        sales_orders.append(
            {
                "external_id": row.get("id", "").strip(),
                "order_number": row.get("order_number", "").strip(),
                "customer_id": row.get("customer_id", "").strip(),
                "customer_name": (row.get("customer_id", "").strip() or "Customer"),
                "order_date": _as_iso_date(created_at, _today_iso()),
                "delivery_date": _as_iso_date(row.get("promised_ship_at"), _as_iso_date(created_at, _today_iso())),
                "status": _status_so(row.get("status")),
                "total_amount": _to_float(row.get("total"), 0.0),
                "description": row.get("notes", "").strip(),
                "notes": row.get("notes", "").strip(),
                "items": [],
                "created_at": created_at,
                "updated_at": row.get("updated_at") or created_at,
                "metadata": {
                    "currency": row.get("currency", "").strip(),
                    "subtotal": _to_float(row.get("subtotal"), 0.0),
                    "tax": _to_float(row.get("tax"), 0.0),
                    "shipping": _to_float(row.get("shipping"), 0.0),
                    "discount": _to_float(row.get("discount"), 0.0),
                    "tenant_id": row.get("tenant_id", "").strip(),
                    "owner_user_id": row.get("owner_user_id", "").strip(),
                },
            }
        )

    risk_events = []
    for row in risk_rows:
        probability = _to_float(row.get("probability"), 0.0)
        impact_score = _to_float(row.get("impact_score"), 0.0)
        scope_type = (row.get("scope_type") or "").strip().lower()
        scope_id = (row.get("scope_id") or "").strip()
        risk_events.append(
            {
                "external_id": row.get("id", "").strip(),
                "title": f"{(row.get('category') or 'Operational').strip().title()} risk",
                "description": row.get("description", "").strip(),
                "risk_type": _risk_type(row.get("category")),
                "severity": _severity(row.get("severity")),
                "status": "OPEN",
                "probability": probability,
                "impact_score": impact_score,
                "risk_score": round(probability * impact_score, 4),
                "supplier_id": scope_id if scope_type == "supplier" else "",
                "order_id": scope_id if scope_type == "order" else "",
                "product_id": scope_id if scope_type in {"item", "product"} else "",
                "detected_at": row.get("created_at") or now,
                "created_at": row.get("created_at") or now,
                "updated_at": row.get("updated_at") or now,
                "metadata": {
                    "category": row.get("category", "").strip(),
                    "source": row.get("source", "").strip(),
                    "detected_by": row.get("detected_by", "").strip(),
                    "scope_type": row.get("scope_type", "").strip(),
                    "scope_id": scope_id,
                    "tenant_id": row.get("tenant_id", "").strip(),
                },
            }
        )

    supplier_kpis = []
    kpi_config = {
        "on_time_delivery_rate": {"target": 0.95, "unit": "%"},
        "defect_rate": {"target": 0.02, "unit": "%"},
        "lead_time_days": {"target": 10.0, "unit": "days"},
        "fulfillment_rate": {"target": 0.95, "unit": "%"},
        "backlog_orders": {"target": 5.0, "unit": "count"},
    }
    for row in kpi_rows:
        supplier_id = row.get("supplier_id", "").strip()
        period_end_raw = row.get("kpi_date") or now
        period_end = _as_iso_date(period_end_raw, _today_iso())
        period_start = period_end[:8] + "01"
        for kpi_type, cfg in kpi_config.items():
            value = _to_float(row.get(kpi_type), 0.0)
            target = cfg["target"]
            supplier_kpis.append(
                {
                    "external_id": row.get("id", "").strip(),
                    "supplier_id": supplier_id,
                    "kpi_type": kpi_type,
                    "value": value,
                    "target_value": target,
                    "unit": cfg["unit"],
                    "period_start": period_start,
                    "period_end": period_end,
                    "performance_ratio": round(value / target, 4) if target else None,
                    "trend": "stable",
                    "metadata": {
                        "tenant_id": row.get("tenant_id", "").strip(),
                        "source_row_created_at": row.get("created_at") or now,
                    },
                    "created_at": row.get("created_at") or now,
                    "updated_at": row.get("updated_at") or now,
                }
            )

    return {
        "suppliers": suppliers,
        "products": list(products.values()),
        "warehouses": list(warehouses.values()),
        "inventory_items": inventory_items,
        "purchase_orders": purchase_orders,
        "sales_orders": sales_orders,
        "risk_events": risk_events,
        "supplier_kpis": supplier_kpis,
    }


def import_data(
    mongo_uri: str,
    db_name: str,
    data_dir: Path,
    drop_existing: bool = False,
    dry_run: bool = False,
) -> Dict[str, int]:
    docs_by_collection = build_documents(data_dir)
    counts = {name: len(docs) for name, docs in docs_by_collection.items()}

    if dry_run:
        return counts

    client = MongoClient(_norm_uri(mongo_uri), serverSelectionTimeoutMS=5000)
    db = client[db_name]

    for collection_name, docs in docs_by_collection.items():
        collection = db[collection_name]
        if drop_existing:
            collection.delete_many({})
        if docs:
            collection.insert_many(docs)

    return counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Import dummy CSV data into MongoDB")
    parser.add_argument("--mongo-uri", default=os.getenv("MONGO_URI", "localhost"), help="Mongo URI or host")
    parser.add_argument("--db-name", default=os.getenv("MONGO_DB_NAME", DEFAULT_DB_NAME), help="Mongo database name")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Directory containing CSV files")
    parser.add_argument("--drop", action="store_true", help="Delete existing documents in target collections")
    parser.add_argument("--dry-run", action="store_true", help="Build and validate payload without writing to MongoDB")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir).resolve()
    if not data_dir.exists():
        raise SystemExit(f"Data directory not found: {data_dir}")

    required_files = [
        "suppliers.csv",
        "inventory_items.csv",
        "purchase_orders.csv",
        "sales_orders.csv",
        "risk_events.csv",
        "supplier_kpis.csv",
    ]
    missing = [f for f in required_files if not (data_dir / f).exists()]
    if missing:
        raise SystemExit(f"Missing CSV files: {', '.join(missing)}")

    counts = import_data(
        mongo_uri=args.mongo_uri,
        db_name=args.db_name,
        data_dir=data_dir,
        drop_existing=args.drop,
        dry_run=args.dry_run,
    )

    mode = "DRY RUN" if args.dry_run else "IMPORTED"
    print(f"{mode} collections in database '{args.db_name}':")
    for name in sorted(counts):
        print(f"- {name}: {counts[name]} docs")


if __name__ == "__main__":
    main()
