"""
Create sample Excel file for testing import functionality
"""
import pandas as pd
from datetime import datetime, timedelta
import uuid

def create_sample_excel():
    """
    Create a sample Excel file with Inventory, Orders, and Risk Analytics sheets
    """
    
    # Create Inventory data
    inventory_data = [
        {
            'name': 'Laptop Dell XPS 15',
            'description': 'High-performance laptop with 16GB RAM',
            'sku': 'DELL-XPS-15-001',
            'category_id': 'CAT-001',
            'supplier_id': 'SUP-001',
            'price': 1499.99,
            'cost': 1200.00,
            'weight': 2.1,
            'quantity': 50,
            'reorder_level': 10,
            'is_active': True
        },
        {
            'name': 'Wireless Mouse Logitech',
            'description': 'Ergonomic wireless mouse',
            'sku': 'LOG-MOUSE-001',
            'category_id': 'CAT-002',
            'supplier_id': 'SUP-002',
            'price': 29.99,
            'cost': 15.00,
            'weight': 0.2,
            'quantity': 200,
            'reorder_level': 50,
            'is_active': True
        },
        {
            'name': 'USB-C Hub 7-in-1',
            'description': 'Multi-port USB-C hub with HDMI, USB 3.0, SD card reader',
            'sku': 'HUB-7IN1-001',
            'category_id': 'CAT-003',
            'supplier_id': 'SUP-003',
            'price': 49.99,
            'cost': 25.00,
            'weight': 0.1,
            'quantity': 75,
            'reorder_level': 20,
            'is_active': True
        }
    ]
    
    # Create Orders data
    orders_data = [
        {
            'order_number': f'ORD-{datetime.now().strftime("%Y%m%d")}-001',
            'customer_name': 'John Smith',
            'customer_email': 'john.smith@example.com',
            'order_date': datetime.now() - timedelta(days=2),
            'delivery_date': datetime.now() + timedelta(days=5),
            'status': 'CONFIRMED',
            'total_amount': 1579.98,
            'items': [
                {
                    'product_id': 'DELL-XPS-15-001',
                    'product_name': 'Laptop Dell XPS 15',
                    'quantity': 1,
                    'unit_price': 1499.99,
                    'total_price': 1499.99
                },
                {
                    'product_id': 'LOG-MOUSE-001',
                    'product_name': 'Wireless Mouse Logitech',
                    'quantity': 1,
                    'unit_price': 29.99,
                    'total_price': 29.99
                }
            ]
        },
        {
            'order_number': f'ORD-{datetime.now().strftime("%Y%m%d")}-002',
            'customer_name': 'Sarah Johnson',
            'customer_email': 'sarah.j@example.com',
            'order_date': datetime.now() - timedelta(days=1),
            'delivery_date': datetime.now() + timedelta(days=3),
            'status': 'PROCESSING',
            'total_amount': 149.97,
            'items': [
                {
                    'product_id': 'HUB-7IN1-001',
                    'product_name': 'USB-C Hub 7-in-1',
                    'quantity': 3,
                    'unit_price': 49.99,
                    'total_price': 149.97
                }
            ]
        }
    ]
    
    # Create Risk Analytics data
    risk_data = [
        {
            'title': 'Supplier Delay Risk - Dell Components',
            'description': 'Potential delay in Dell laptop components due to supply chain disruptions',
            'risk_type': 'SUPPLIER',
            'severity': 'MEDIUM',
            'status': 'INVESTIGATING',
            'probability': 0.6,
            'impact_score': 7.5,
            'supplier_id': 'SUP-001',
            'detected_date': datetime.now() - timedelta(days=1),
            'mitigation_plan': 'Identify alternative suppliers for critical components'
        },
        {
            'title': 'High Demand for Wireless Accessories',
            'description': 'Unexpected increase in demand for wireless peripherals',
            'risk_type': 'DEMAND',
            'severity': 'HIGH',
            'status': 'OPEN',
            'probability': 0.8,
            'impact_score': 8.0,
            'supplier_id': 'SUP-002',
            'detected_date': datetime.now() - timedelta(hours=6),
            'mitigation_plan': 'Increase safety stock and expedite supplier orders'
        },
        {
            'title': 'Logistics Capacity Constraints',
            'description': 'Shipping delays due to carrier capacity limitations',
            'risk_type': 'LOGISTICS',
            'severity': 'LOW',
            'status': 'MITIGATING',
            'probability': 0.3,
            'impact_score': 4.0,
            'supplier_id': None,
            'detected_date': datetime.now() - timedelta(days=3),
            'mitigation_plan': 'Engage backup shipping carriers'
        }
    ]
    
    # Create DataFrames
    inventory_df = pd.DataFrame(inventory_data)
    orders_df = pd.DataFrame(orders_data)
    risk_df = pd.DataFrame(risk_data)
    
    # Create Excel writer
    filename = 'sample_supplymind_data.xlsx'
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        inventory_df.to_excel(writer, sheet_name='Inventory', index=False)
        orders_df.to_excel(writer, sheet_name='Orders', index=False)
        risk_df.to_excel(writer, sheet_name='Risk Analytics', index=False)
    
    print(f"Sample Excel file created: {filename}")
    print(f"Inventory records: {len(inventory_data)}")
    print(f"Orders records: {len(orders_data)}")
    print(f"Risk Analytics records: {len(risk_data)}")
    
    return filename

if __name__ == "__main__":
    create_sample_excel()
