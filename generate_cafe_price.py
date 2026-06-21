import sqlite3
import datetime
import random

def generate_target_table():
    db_filename = "cafe_project.db"
    
    # 1. Connect to your existing database
    conn = sqlite3.connect(db_filename)
    cursor = conn.cursor()
    
    # 2. Create the brand new 'order_cafe' table
    cursor.execute("DROP TABLE IF EXISTS order_cafe")
    cursor.execute("""
        CREATE TABLE order_cafe (
            order_date TEXT,
            item_name TEXT,
            price_charged REAL,
            quantity_sold INTEGER
        )
    """)
    print(f"📁 Successfully created table 'order_cafe' inside '{db_filename}'")

    # 3. Optimally tuned economic profiles to guarantee realistic peaks
    menu_profiles = {
        "Iced Latte": {
            "base_demand": 140,
            "price_sensitivity": 0.45,
            "price_range": (100, 260),      # Peak should land around $155
        },
        "Espresso": {
            "base_demand": 95,
            "price_sensitivity": 0.40,
            "price_range": (60, 200),       # Peak should land around $118
        },
        "Chocolate Croissant": {
            "base_demand": 110,
            "price_sensitivity": 0.50,
            "price_range": (80, 200),       # Peak should land around $110
        },
    }

    # 4. Timeline mapping (10 years to reach industrial volume)
    end_date = datetime.date.today()
    start_date = end_date - datetime.timedelta(days=3653)

    insert_query = "INSERT INTO order_cafe (order_date, item_name, price_charged, quantity_sold) VALUES (?, ?, ?, ?)"
    batch_records = []

    print("⏳ Generating 10,000+ realistic transaction rows...")
    current_date = start_date
    while current_date <= end_date:
        for item, stats in menu_profiles.items():
            price = random.randint(stats["price_range"][0], stats["price_range"][1])

            # Law of Demand Equation: Q = Base - (Sensitivity * Price)
            expected_quantity = stats["base_demand"] - (stats["price_sensitivity"] * price)

            # Add natural operational noise
            noise = random.randint(-6, 6)
            quantity_sold = max(0, int(expected_quantity + noise))

            batch_records.append((
                str(current_date),
                item,
                float(price),
                int(quantity_sold)
            ))

        current_date += datetime.timedelta(days=1)

    # 5. Bulk commit to disk
    cursor.executemany(insert_query, batch_records)
    conn.commit()
    conn.close()

    print(f"🎉 Success! Data completely loaded into the 'order_cafe' table.")
    print(f"📊 Total high-fidelity records loaded: {len(batch_records)} rows")

if __name__ == "__main__":
    generate_target_table()