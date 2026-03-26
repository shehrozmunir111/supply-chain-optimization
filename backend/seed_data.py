import asyncio
import random
from datetime import datetime, timedelta
from faker import Faker

from app.core.config import settings

fake = Faker()

NUM_USERS = 50
NUM_SUPPLIERS = 30
NUM_PRODUCTS = 500
NUM_WAREHOUSES = 20
NUM_INVENTORY = 1000
NUM_ORDERS = 200
NUM_DEMAND_HISTORY = 500
NUM_FORECASTS = 100

ORDER_STATUSES = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED', 'CANCELLED']


async def seed_database():
    import psycopg2
    import json
    
    sync_url = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
    conn = psycopg2.connect(sync_url)
    conn.autocommit = True
    cursor = conn.cursor()
    
    print("Clearing existing data...")
    cursor.execute("TRUNCATE TABLE order_items, orders, inventory, warehouses, products, suppliers, users, demand_history, forecasts RESTART IDENTITY CASCADE")
    print("Data cleared.")
    
    print("Seeding users...")
    cursor.execute(
        "INSERT INTO users (email, username, hashed_password, full_name, role, is_active) VALUES (%s, %s, %s, %s, %s, %s)",
        ("admin@company.com", "admin", "$2b$12$6DfgrNNIS.2Z6RaOHZYwUO5c.c/LdAomFvNLeH9TnIjO0xrJUzuPC", "System Administrator", "ADMIN", True)
    )
    print("Created admin@company.com user")
    
    for i in range(NUM_USERS):
        cursor.execute(
            "INSERT INTO users (email, username, hashed_password, full_name, role, is_active) VALUES (%s, %s, %s, %s, %s, %s)",
            (f"user{i}@example.com", f"user{i}", f"$2b$12$dummyhash{i}", fake.name(), random.choice(['ADMIN', 'MANAGER', 'VIEWER']), True)
        )
    print(f"Created {NUM_USERS} users")
    
    print("Seeding suppliers...")
    for i in range(NUM_SUPPLIERS):
        cursor.execute(
            "INSERT INTO suppliers (name, supplier_code, contact_name, contact_email, contact_phone, address, city, country, status, rating, on_time_delivery_rate, quality_score, lead_time_days, moq) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (fake.company(), f"SUPP-{i+1:04d}", fake.name(), fake.company_email(), fake.phone_number(), fake.street_address(), fake.city(), 'USA', 'active', round(random.uniform(3.0, 5.0), 1), round(random.uniform(80, 100), 1), round(random.uniform(85, 100), 1), random.randint(1, 30), random.randint(1, 50))
        )
    print(f"Created {NUM_SUPPLIERS} suppliers")
    
    print("Seeding products...")
    categories = ['RAW_MATERIAL', 'WORK_IN_PROGRESS', 'FINISHED_GOOD', 'SPARE_PART']
    statuses = ['ACTIVE', 'DISCONTINUED', 'OBSOLETE']
    units = ['EA', 'KG', 'LB', 'BOX', 'PALLET']
    for i in range(NUM_PRODUCTS):
        cursor.execute(
            "INSERT INTO products (sku, name, description, category, status, unit_of_measure, weight_kg, dimensions_cm, standard_cost, standard_price, lead_time_days, min_order_quantity, safety_stock_days, preferred_supplier_id, is_tracked, is_perishable, shelf_life_days, custom_metadata, tags) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (f"SKU-{i+1:05d}", fake.catch_phrase(), fake.text(max_nb_chars=200), random.choice(categories), random.choice(statuses), random.choice(units), round(random.uniform(0.1, 100.0), 2), f"{random.randint(10,100)}x{random.randint(10,100)}x{random.randint(10,100)}", round(random.uniform(5.0, 500.0), 2), round(random.uniform(10.0, 1000.0), 2), random.randint(1, 30), random.randint(1, 100), random.randint(0, 14), random.randint(1, NUM_SUPPLIERS) if random.random() > 0.3 else None, random.random() > 0.1, random.random() > 0.8, random.randint(30, 365) if random.random() > 0.8 else None, json.dumps({"brand": fake.word(), "origin": fake.country()}), json.dumps([fake.word() for _ in range(random.randint(0, 5))]))
        )
    print(f"Created {NUM_PRODUCTS} products")
    
    print("Seeding warehouses...")
    warehouse_types = ['DISTRIBUTION_CENTER', 'REGIONAL_WAREHOUSE', 'LOCAL_WAREHOUSE', 'CROSS_DOCK']
    for i in range(NUM_WAREHOUSES):
        cursor.execute(
            "INSERT INTO warehouses (name, code, description, warehouse_type, address_line1, city, state, country, postal_code, latitude, longitude, capacity_cubic_meters, capacity_weight_kg, current_utilization, is_active, is_transfer_enabled, contact_name, contact_phone, contact_email, operating_hours) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (f"{fake.city()} Distribution Center", f"WH-{i+1:03d}", fake.text(max_nb_chars=100), random.choice(warehouse_types), fake.street_address(), fake.city(), fake.state_abbr(), 'USA', fake.zipcode(), round(fake.latitude(), 6), round(fake.longitude(), 6), random.randint(1000, 50000), random.randint(5000, 500000), round(random.uniform(0, 100), 2), random.random() > 0.1, random.random() > 0.3, fake.name(), fake.phone_number(), fake.company_email(), "9:00 AM - 6:00 PM")
        )
    print(f"Created {NUM_WAREHOUSES} warehouses")
    
    print("Seeding inventory...")
    inv_statuses = ['AVAILABLE', 'RESERVED', 'QUARANTINE', 'DAMAGED']
    product_warehouse_combos = set()
    while len(product_warehouse_combos) < NUM_INVENTORY:
        combo = (random.randint(1, NUM_PRODUCTS), random.randint(1, NUM_WAREHOUSES))
        product_warehouse_combos.add(combo)
    
    for product_id, warehouse_id in product_warehouse_combos:
        qty = random.randint(0, 10000)
        reserved = random.randint(0, qty // 2)
        cursor.execute(
            "INSERT INTO inventory (product_id, warehouse_id, quantity_on_hand, quantity_reserved, quantity_available, reorder_point, reorder_quantity, safety_stock, max_stock, status, average_daily_usage, average_lead_time_days) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (product_id, warehouse_id, qty, reserved, qty - reserved, random.randint(10, 500), random.randint(50, 1000), random.randint(10, 100), random.randint(1000, 15000), random.choice(inv_statuses), round(random.uniform(1, 50), 2), round(random.uniform(1, 14), 1))
        )
    print(f"Created {NUM_INVENTORY} inventory items")
    
    print("Seeding orders...")
    order_types = ['PURCHASE', 'TRANSFER']
    for i in range(NUM_ORDERS):
        order_date = datetime.utcnow() - timedelta(days=random.randint(0, 180))
        expected_date = order_date + timedelta(days=random.randint(1, 14))
        cursor.execute(
            "INSERT INTO orders (order_type, status, supplier_id, source_warehouse_id, target_warehouse_id, expected_date, notes, created_by) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (random.choice(order_types), random.choice(ORDER_STATUSES), random.randint(1, NUM_SUPPLIERS) if random.random() > 0.3 else None, random.randint(1, NUM_WAREHOUSES) if random.random() > 0.5 else None, random.randint(1, NUM_WAREHOUSES), expected_date, fake.text(max_nb_chars=100) if random.random() > 0.5 else None, random.randint(1, NUM_USERS))
        )
        
        for j in range(random.randint(1, 10)):
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price, received_quantity) VALUES (%s, %s, %s, %s, %s)",
                (i + 1, random.randint(1, NUM_PRODUCTS), random.randint(1, 100), round(random.uniform(10, 500), 2), random.randint(0, 100) if random.random() > 0.3 else 0)
            )
    print(f"Created {NUM_ORDERS} orders with items")

    print("Seeding demand history...")
    model_types = ['prophet', 'lstm', 'arima', 'ensemble']
    for i in range(NUM_DEMAND_HISTORY):
        days_ago = random.randint(1, 180)
        date = datetime.utcnow() - timedelta(days=days_ago)
        cursor.execute(
            "INSERT INTO demand_history (product_id, warehouse_id, date, quantity, unit_price) VALUES (%s, %s, %s, %s, %s)",
            (random.randint(1, NUM_PRODUCTS), random.randint(1, NUM_WAREHOUSES), date, random.randint(10, 500), round(random.uniform(10, 500), 2))
        )
    print(f"Created {NUM_DEMAND_HISTORY} demand history records")

    print("Seeding forecasts...")
    model_types = ['prophet', 'lstm', 'arima', 'ensemble']
    for i in range(NUM_FORECASTS):
        forecast_date = datetime.utcnow() + timedelta(days=random.randint(1, 60))
        base_qty = random.randint(50, 300)
        cursor.execute(
            "INSERT INTO forecasts (product_id, warehouse_id, forecast_date, horizon_days, predicted_quantity, confidence_lower, confidence_upper, model_type) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (random.randint(1, NUM_PRODUCTS), random.randint(1, NUM_WAREHOUSES), forecast_date, random.randint(7, 60), base_qty, base_qty * 0.7, base_qty * 1.3, random.choice(model_types))
        )
    print(f"Created {NUM_FORECASTS} forecasts")
    
    cursor.close()
    conn.close()
    
    print("\n=== Database seeded successfully! ===")
    print(f"Users: {NUM_USERS}")
    print(f"Suppliers: {NUM_SUPPLIERS}")
    print(f"Products: {NUM_PRODUCTS}")
    print(f"Warehouses: {NUM_WAREHOUSES}")
    print(f"Inventory: {NUM_INVENTORY}")
    print(f"Orders: {NUM_ORDERS}")
    print(f"Demand History: {NUM_DEMAND_HISTORY}")
    print(f"Forecasts: {NUM_FORECASTS}")


if __name__ == "__main__":
    asyncio.run(seed_database())
