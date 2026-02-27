"""
Seed MongoDB with targeted records that trigger at least 2 anomalies
for each detection category:
- demand
- inventory
- supplier
- price
- logistics
"""

import os
import sys
from datetime import datetime, timedelta, timezone

import django
from dotenv import load_dotenv

# Configure Django + env so api.mongo can resolve settings and Mongo URI.
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.append(BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "api.settings")
django.setup()

from api.mongo import get_db  # noqa: E402


SEED_PREFIX = "seed2x"


def _iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _reset_seed_data(db):
    db.inventory_items.delete_many({"id": {"$regex": f"^{SEED_PREFIX}_"}})
    db.suppliers.delete_many({"id": {"$regex": f"^{SEED_PREFIX}_"}})
    db.supplier_kpis.delete_many({"supplier_id": {"$regex": f"^{SEED_PREFIX}_"}})
    db.purchase_orders.delete_many({"id": {"$regex": f"^{SEED_PREFIX}_"}})


def _get_reference_data(db):
    supplier = db.suppliers.find_one({}, {"_id": 0, "id": 1, "name": 1})
    if not supplier:
        supplier = {"id": f"{SEED_PREFIX}_fallback_supplier", "name": "Seed Fallback Supplier"}

    products = list(
        db.products.find(
            {},
            {"_id": 0, "id": 1, "name": 1, "sku": 1, "category_id": 1, "supplier_id": 1, "cost": 1},
        ).limit(3)
    )
    if not products:
        products = [
            {
                "id": f"{SEED_PREFIX}_fallback_product_1",
                "name": "Seed Fallback Product 1",
                "sku": f"{SEED_PREFIX.upper()}-FB-1",
                "category_id": "",
                "supplier_id": supplier["id"],
                "cost": 20.0,
            },
            {
                "id": f"{SEED_PREFIX}_fallback_product_2",
                "name": "Seed Fallback Product 2",
                "sku": f"{SEED_PREFIX.upper()}-FB-2",
                "category_id": "",
                "supplier_id": supplier["id"],
                "cost": 30.0,
            },
        ]
    return {"supplier": supplier, "products": products}


def _make_po(
    *,
    order_id: str,
    order_number: str,
    created_at: str,
    updated_at: str,
    supplier_id: str,
    supplier_name: str,
    product: dict,
    quantity: int,
    unit_price: float,
    total: float,
    status: str = "confirmed",
    on_time_delivery: bool = True,
    delivery_delay_days: int = 0,
):
    subtotal = round(float(quantity) * float(unit_price), 2)
    return {
        "id": order_id,
        "order_number": order_number,
        "status": status,
        "currency": "USD",
        "supplier_id": supplier_id,
        "supplier_name": supplier_name,
        "product_id": product.get("id", ""),
        "item_id": product.get("id", ""),
        "product_name": product.get("name", ""),
        "product_sku": product.get("sku", ""),
        "category_id": product.get("category_id", ""),
        "quantity": quantity,
        "unit_cost": unit_price,
        "unit_price": unit_price,
        "subtotal": subtotal,
        "tax": 0.0,
        "shipping": 0.0,
        "discount": 0.0,
        "total": total,
        "total_amount": total,
        "order_date": created_at[:10],
        "delivery_date": created_at[:10],
        "expected_receipt_at": created_at,
        "on_time_delivery": on_time_delivery,
        "delivery_delay_days": delivery_delay_days,
        "created_at": created_at,
        "updated_at": updated_at,
    }


def _seed_demand(db, now: datetime, ref: dict):
    supplier = ref["supplier"]
    product = ref["products"][0]

    # Baseline daily demand (stable), now represented in purchase_orders.
    for i in range(12):
        day = now - timedelta(days=22 - i)
        created = _iso(day)
        db.purchase_orders.insert_one(
            _make_po(
                order_id=f"{SEED_PREFIX}_po_demand_base_{i}",
                order_number=f"{SEED_PREFIX.upper()}-PO-D-B-{i}",
                supplier_id=supplier["id"],
                supplier_name=supplier["name"],
                product=product,
                quantity=10,
                unit_price=120.0,
                total=1200.0,
                created_at=created,
                updated_at=created,
            )
        )

    # Two strong spikes -> demand anomalies
    for i, amount in enumerate([12000.0, 15000.0], start=1):
        day = now - timedelta(days=2 - i)
        created = _iso(day)
        db.purchase_orders.insert_one(
            _make_po(
                order_id=f"{SEED_PREFIX}_po_demand_spike_{i}",
                order_number=f"{SEED_PREFIX.upper()}-PO-D-S-{i}",
                supplier_id=supplier["id"],
                supplier_name=supplier["name"],
                product=product,
                quantity=100,
                unit_price=amount / 100.0,
                total=amount,
                created_at=created,
                updated_at=created,
            )
        )


def _seed_inventory(db, now: datetime):
    # Two stockout-risk items -> at least 2 inventory anomalies
    for i in range(2):
        db.inventory_items.insert_one(
            {
                "id": f"{SEED_PREFIX}_inv_low_{i}",
                "product_id": f"{SEED_PREFIX}_product_low_{i}",
                "product_name": f"Seed Low Stock Product {i}",
                "product_sku": f"{SEED_PREFIX.upper()}-LOW-{i}",
                "warehouse_id": "warehouse-a",
                "warehouse_name": "Warehouse A",
                "quantity": 1,
                "quantity_on_hand": 1,
                "reorder_point": 25,
                "minimum_stock_level": 25,
                "maximum_stock_level": 100,
                "created_at": _iso(now),
                "updated_at": _iso(now),
            }
        )


def _seed_suppliers(db, now: datetime):
    # Two poor-performance suppliers -> at least 2 supplier anomalies
    countries = ["Russia", "Ukraine"]  # high geographic risk in detector map
    for i in range(2):
        supplier_id = f"{SEED_PREFIX}_supplier_{i}"
        db.suppliers.insert_one(
            {
                "id": supplier_id,
                "name": f"Seed Risk Supplier {i}",
                "country": countries[i],
                "city": f"City {i}",
                "created_at": _iso(now),
                "updated_at": _iso(now),
            }
        )
        db.supplier_kpis.insert_one(
            {
                "supplier_id": supplier_id,
                "financial_risk_score": 92.0,
                "dependency_ratio": 0.92,
                "on_time_delivery_rate": 0.45,
                "quality_score": 0.55,
                "avg_lead_time": 28.0,
                "order_count": 20,
                "total_value": 50000.0,
                "created_at": _iso(now),
                "updated_at": _iso(now),
            }
        )


def _seed_price(db, now: datetime, ref: dict):
    supplier = ref["supplier"]
    products = ref["products"]
    product_a = products[0]
    product_b = products[1] if len(products) > 1 else products[0]

    # Two item histories with one large jump/drop each -> at least 2 price anomalies
    series = [
        (product_a, [20.0, 21.0, 22.0, 90.0]),  # spike
        (product_b, [30.0, 29.0, 31.0, 10.0]),  # drop
    ]
    for product, prices in series:
        for i, price in enumerate(prices):
            day = now - timedelta(days=6 - i)
            created = _iso(day)
            db.purchase_orders.insert_one(
                _make_po(
                    order_id=f"{SEED_PREFIX}_po_price_{product.get('id', 'unknown')}_{i}",
                    order_number=f"{SEED_PREFIX.upper()}-PO-P-{product.get('sku', 'X')}-{i}",
                    supplier_id=product.get("supplier_id") or supplier["id"],
                    supplier_name=supplier["name"],
                    product=product,
                    quantity=20,
                    unit_price=price,
                    total=price * 20,
                    created_at=created,
                    updated_at=created,
                )
            )


def _seed_logistics(db, now: datetime, ref: dict):
    supplier = ref["supplier"]
    product = ref["products"][0]

    # Four days so detector has >3 records; last two days are delayed.
    daily_specs = [
        (4, True, 0),
        (3, True, 0),
        (0, False, 8),
        (0, False, 12),
    ]
    for day_index, (on_time_shipments, on_time_flag, delay_days) in enumerate(daily_specs):
        day = now - timedelta(days=4 - day_index)
        # Insert 4 shipments/day for stable grouping.
        for j in range(4):
            is_on_time = j < on_time_shipments
            created = _iso(day)
            db.purchase_orders.insert_one(
                _make_po(
                    order_id=f"{SEED_PREFIX}_po_log_{day_index}_{j}",
                    order_number=f"{SEED_PREFIX.upper()}-PO-L-{day_index}-{j}",
                    supplier_id=supplier["id"],
                    supplier_name=supplier["name"],
                    product=product,
                    quantity=10,
                    unit_price=25.0,
                    total=250.0,
                    status="delivered",
                    on_time_delivery=is_on_time if on_time_flag else False,
                    delivery_delay_days=0 if is_on_time else delay_days,
                    created_at=created,
                    updated_at=created,
                )
            )


def main():
    db = get_db()
    if db is None:
        raise SystemExit("MongoDB not configured or unavailable.")

    now = datetime.now(timezone.utc)
    ref = _get_reference_data(db)
    _reset_seed_data(db)
    _seed_demand(db, now, ref)
    _seed_inventory(db, now)
    _seed_suppliers(db, now)
    _seed_price(db, now, ref)
    _seed_logistics(db, now, ref)

    print("Seed complete:")
    print("- inventory_items:", db.inventory_items.count_documents({"id": {"$regex": f"^{SEED_PREFIX}_"}}))
    print("- suppliers:", db.suppliers.count_documents({"id": {"$regex": f"^{SEED_PREFIX}_"}}))
    print("- supplier_kpis:", db.supplier_kpis.count_documents({"supplier_id": {"$regex": f"^{SEED_PREFIX}_"}}))
    print("- purchase_orders:", db.purchase_orders.count_documents({"id": {"$regex": f"^{SEED_PREFIX}_"}}))


if __name__ == "__main__":
    main()
