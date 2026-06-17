import os
import csv
import datetime
from sqlalchemy import create_engine, MetaData, Table, Column, String, Integer, Numeric, Boolean, Date, ForeignKey, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load env variables from backend/.env if available
load_dotenv(dotenv_path="backend/.env")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database.db")
print(f"Connecting to database: {DATABASE_URL}")

engine = create_engine(DATABASE_URL)
metadata = MetaData()

# Define schema programmatically using SQLAlchemy Core so it creates tables dynamically
products = Table(
    'products', metadata,
    Column('product_id', String(10), primary_key=True),
    Column('product_name', String(100), nullable=False),
    Column('brand', String(50), nullable=False),
    Column('category', String(50), nullable=False),
    Column('sub_category', String(50), nullable=False),
    Column('pack_size_ml', Integer, nullable=False),
    Column('unit_price', Numeric(10, 2), nullable=False)
)

stores = Table(
    'stores', metadata,
    Column('store_id', String(10), primary_key=True),
    Column('store_name', String(100), nullable=False),
    Column('city', String(50), nullable=False),
    Column('region', String(50), nullable=False),
    Column('store_format', String(50), nullable=False)
)

sales = Table(
    'sales', metadata,
    Column('sales_id', Integer, primary_key=True, autoincrement=True),
    Column('week_start_date', Date, nullable=False),
    Column('product_id', String(10), ForeignKey('products.product_id'), nullable=False),
    Column('store_id', String(10), ForeignKey('stores.store_id'), nullable=False),
    Column('units_sold', Integer, nullable=False),
    Column('revenue', Numeric(12, 2), nullable=False),
    Column('promotion_flag', Boolean, nullable=False, default=False),
    Column('promotion_type', String(50)),
    Column('discount_pct', Numeric(5, 2), default=0.00)
)

inventory = Table(
    'inventory', metadata,
    Column('inventory_id', Integer, primary_key=True, autoincrement=True),
    Column('week_start_date', Date, nullable=False),
    Column('product_id', String(10), ForeignKey('products.product_id'), nullable=False),
    Column('store_id', String(10), ForeignKey('stores.store_id'), nullable=False),
    Column('opening_stock', Integer, nullable=False),
    Column('units_received', Integer, nullable=False),
    Column('units_sold', Integer, nullable=False),
    Column('closing_stock', Integer, nullable=False),
    Column('stockout_flag', Boolean, nullable=False, default=False)
)

campaigns = Table(
    'campaigns', metadata,
    Column('campaign_id', String(10), primary_key=True),
    Column('product_id', String(10), ForeignKey('products.product_id'), nullable=False),
    Column('campaign_name', String(150), nullable=False),
    Column('spend', Numeric(12, 2), nullable=False),
    Column('impressions', Integer, nullable=False),
    Column('clicks', Integer, nullable=False),
    Column('conversions', Integer, nullable=False),
    Column('attributed_sales', Numeric(12, 2), nullable=False)
)

def seed():
    print("Recreating database tables...")
    # Clean up first
    metadata.reflect(bind=engine)
    metadata.drop_all(bind=engine)
    metadata.create_all(bind=engine)
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # 1. Seed Products
        print("Seeding products...")
        with open("data_generation/data/products.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            prod_records = [row for row in reader]
            session.execute(products.insert(), prod_records)
            
        # 2. Seed Stores
        print("Seeding stores...")
        with open("data_generation/data/stores.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            store_records = [row for row in reader]
            session.execute(stores.insert(), store_records)
            
        # 3. Seed Campaigns
        print("Seeding campaigns...")
        with open("data_generation/data/campaigns.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            camp_records = []
            for row in reader:
                camp_records.append({
                    "campaign_id": row["campaign_id"],
                    "product_id": row["product_id"],
                    "campaign_name": row["campaign_name"],
                    "spend": float(row["spend"]),
                    "impressions": int(row["impressions"]),
                    "clicks": int(row["clicks"]),
                    "conversions": int(row["conversions"]),
                    "attributed_sales": float(row["attributed_sales"])
                })
            session.execute(campaigns.insert(), camp_records)
            
        # 4. Seed Sales
        print("Seeding sales (this might take a few seconds)...")
        with open("data_generation/data/sales.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            sales_records = []
            for row in reader:
                sales_records.append({
                    "week_start_date": datetime.datetime.strptime(row["week_start_date"], "%Y-%m-%d").date(),
                    "product_id": row["product_id"],
                    "store_id": row["store_id"],
                    "units_sold": int(row["units_sold"]),
                    "revenue": float(row["revenue"]),
                    "promotion_flag": row["promotion_flag"].lower() == "true",
                    "promotion_type": row["promotion_type"],
                    "discount_pct": float(row["discount_pct"])
                })
            session.execute(sales.insert(), sales_records)

        # 5. Seed Inventory
        print("Seeding inventory...")
        with open("data_generation/data/inventory.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            inv_records = []
            for row in reader:
                inv_records.append({
                    "week_start_date": datetime.datetime.strptime(row["week_start_date"], "%Y-%m-%d").date(),
                    "product_id": row["product_id"],
                    "store_id": row["store_id"],
                    "opening_stock": int(row["opening_stock"]),
                    "units_received": int(row["units_received"]),
                    "units_sold": int(row["units_sold"]),
                    "closing_stock": int(row["closing_stock"]),
                    "stockout_flag": row["stockout_flag"].lower() == "true"
                })
            session.execute(inventory.insert(), inv_records)
            
        session.commit()
        print("Database seeding completed successfully!")
        
        # Verify counts
        for table_name, table_obj in [("products", products), ("stores", stores), ("campaigns", campaigns), ("sales", sales), ("inventory", inventory)]:
            count = session.query(table_obj).count()
            print(f"Table '{table_name}' has {count} records.")
            
    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        session.close()

if __name__ == "__main__":
    seed()
