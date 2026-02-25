"""
Create large sample Excel file for testing automated import functionality
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uuid
import random

def create_large_sample_excel():
    """
    Create a large sample Excel file with realistic data for testing automated processing
    """
    
    # Generate realistic inventory data (500 items)
    np.random.seed(42)
    
    # Categories and suppliers
    categories = ['Electronics', 'Furniture', 'Office Supplies', 'Industrial', 'Medical', 'Food & Beverage']
    suppliers = ['TechCorp', 'FurniMax', 'OfficeDepot', 'IndusPro', 'MedSupply', 'FoodCorp']
    
    inventory_data = []
    for i in range(500):
        category = random.choice(categories)
        supplier = random.choice(suppliers)
        
        # Generate realistic data with some outliers for anomaly detection
        base_price = np.random.normal(100, 50)  # Normal distribution around $100
        base_price = max(5, base_price)  # Minimum price of $5
        
        # Add some outliers (1% of items)
        if random.random() < 0.01:
            base_price *= random.choice([0.1, 10])  # Very cheap or very expensive
        
        quantity = int(np.random.gamma(2, 25))  # Gamma distribution for inventory
        quantity = max(0, quantity)
        
        # Low stock items for anomaly detection
        if random.random() < 0.05:
            quantity = random.randint(0, 5)
        
        inventory_data.append({
            'name': f'Product {i+1:03d} - {category}',
            'description': f'Description for product {i+1} in {category} category',
            'sku': f'SKU-{category[:3].upper()}-{i+1:04d}',
            'category_id': f'CAT-{categories.index(category)+1:03d}',
            'supplier_id': f'SUP-{suppliers.index(supplier)+1:03d}',
            'price': round(base_price, 2),
            'cost': round(base_price * 0.7, 2),  # 70% of price
            'weight': round(np.random.uniform(0.1, 50), 2),
            'quantity': quantity,
            'reorder_level': random.randint(5, 50),
            'is_active': random.random() > 0.05  # 95% active
        })
    
    # Generate realistic orders data (300 orders)
    orders_data = []
    for i in range(300):
        order_date = datetime.now() - timedelta(days=random.randint(1, 90))
        delivery_date = order_date + timedelta(days=random.randint(1, 14))
        
        # Generate order items
        num_items = random.randint(1, 5)
        items = []
        total_amount = 0
        
        for j in range(num_items):
            product = random.choice(inventory_data)
            quantity = random.randint(1, 10)
            unit_price = product['price']
            total_price = quantity * unit_price
            total_amount += total_price
            
            items.append({
                'product_id': product['sku'],
                'product_name': product['name'],
                'quantity': quantity,
                'unit_price': unit_price,
                'total_price': total_price
            })
        
        # Add some high-value orders for anomaly detection
        if random.random() < 0.02:
            total_amount *= random.uniform(5, 20)  # Very high value orders
        
        status_options = ['PENDING', 'CONFIRMED', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED']
        weights = [0.1, 0.2, 0.25, 0.2, 0.2, 0.05]  # Most orders are in progress or delivered
        status = np.random.choice(status_options, p=weights)
        
        orders_data.append({
            'order_number': f'ORD-{order_date.strftime("%Y%m%d")}-{i+1:03d}',
            'customer_name': f'Customer {i+1}',
            'customer_email': f'customer{i+1}@example.com',
            'order_date': order_date,
            'delivery_date': delivery_date,
            'status': status,
            'total_amount': round(total_amount, 2),
            'items': items
        })
    
    # Generate realistic risk analytics data (100 risks)
    risk_types = ['SUPPLIER', 'DEMAND', 'LOGISTICS', 'FINANCIAL', 'COMPLIANCE', 'OPERATIONAL', 'ENVIRONMENTAL']
    severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    statuses = ['OPEN', 'INVESTIGATING', 'MITIGATING', 'RESOLVED', 'CLOSED']
    
    risk_data = []
    for i in range(100):
        risk_type = random.choice(risk_types)
        severity = random.choice(severities)
        
        # Higher probability for higher severity risks
        if random.random() < 0.1:
            severity = 'CRITICAL'
        elif random.random() < 0.2:
            severity = 'HIGH'
        
        detected_date = datetime.now() - timedelta(days=random.randint(0, 60))
        
        # Generate realistic probability and impact scores
        probability = np.random.beta(2, 5)  # Beta distribution skewed towards lower probabilities
        impact_score = np.random.gamma(2, 2)  # Gamma distribution for impact
        impact_score = min(10, impact_score)  # Cap at 10
        
        # High impact risks for anomaly detection
        if random.random() < 0.05:
            impact_score = random.uniform(8.5, 10)
        
        risk_data.append({
            'title': f'{risk_type} Risk #{i+1}: {random.choice(["Delay", "Shortage", "Quality Issue", "Cost Increase", "Compliance Violation"])}',
            'description': f'Detailed description of {risk_type.lower()} risk #{i+1} requiring attention',
            'risk_type': risk_type,
            'severity': severity,
            'status': random.choice(statuses),
            'probability': round(probability, 3),
            'impact_score': round(impact_score, 2),
            'supplier_id': random.choice([f'SUP-{j+1:03d}' for j in range(len(suppliers))]),
            'detected_date': detected_date,
            'mitigation_plan': f'Mitigation strategy for {risk_type.lower()} risk #{i+1}'
        })
    
    # Create DataFrames
    inventory_df = pd.DataFrame(inventory_data)
    orders_df = pd.DataFrame(orders_data)
    risk_df = pd.DataFrame(risk_data)
    
    # Create Excel writer
    filename = 'large_sample_supplymind_data.xlsx'
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        inventory_df.to_excel(writer, sheet_name='Inventory', index=False)
        orders_df.to_excel(writer, sheet_name='Orders', index=False)
        risk_df.to_excel(writer, sheet_name='Risk Analytics', index=False)
    
    print(f"Large sample Excel file created: {filename}")
    print(f"Inventory records: {len(inventory_data)}")
    print(f"Orders records: {len(orders_data)}")
    print(f"Risk Analytics records: {len(risk_data)}")
    
    # Calculate file size
    file_size = pd.read_excel(filename).memory_usage(deep=True).sum()
    print(f"Estimated file size: {file_size / 1024 / 1024:.2f} MB")
    
    # Show some statistics for anomaly detection
    print("\nData Statistics (for anomaly detection testing):")
    print(f"Inventory - Price outliers: {len([p for p in inventory_data if p['price'] > 500 or p['price'] < 10])}")
    print(f"Inventory - Low stock items: {len([p for p in inventory_data if p['quantity'] < 5])}")
    print(f"Orders - High value orders: {len([o for o in orders_data if o['total_amount'] > 5000])}")
    print(f"Risks - High impact risks: {len([r for r in risk_data if r['impact_score'] > 8])}")
    
    return filename

if __name__ == "__main__":
    create_large_sample_excel()
