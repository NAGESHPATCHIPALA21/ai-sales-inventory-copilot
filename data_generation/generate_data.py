import os
import csv
import random
import datetime

# Seed for reproducibility
random.seed(42)

def generate_datasets():
    print("Starting data generation...")
    os.makedirs("data_generation/data", exist_ok=True)
    
    # 1. Product Master
    products = [
        # Carbonated Drinks
        {"product_id": "P001", "product_name": "FizzCo Cola Classic", "brand": "FizzCo", "category": "Carbonated Drinks", "sub_category": "Cola", "pack_size_ml": 500, "unit_price": 1.99},
        {"product_id": "P002", "product_name": "FizzCo Cola Zero", "brand": "FizzCo", "category": "Carbonated Drinks", "sub_category": "Cola", "pack_size_ml": 500, "unit_price": 2.10},
        {"product_id": "P003", "product_name": "FizzCo Lemon-Lime Sparkle", "brand": "FizzCo", "category": "Carbonated Drinks", "sub_category": "Lemon-Lime", "pack_size_ml": 1000, "unit_price": 2.99},
        {"product_id": "P004", "product_name": "FizzCo Orange Burst", "brand": "FizzCo", "category": "Carbonated Drinks", "sub_category": "Orange", "pack_size_ml": 500, "unit_price": 1.89},
        
        # Juice
        {"product_id": "P005", "product_name": "PureDrop Orange Juice 100%", "brand": "PureDrop", "category": "Juice", "sub_category": "Orange Juice", "pack_size_ml": 1000, "unit_price": 4.49},
        {"product_id": "P006", "product_name": "PureDrop Apple Orchard Pure", "brand": "PureDrop", "category": "Juice", "sub_category": "Apple Juice", "pack_size_ml": 1000, "unit_price": 3.99},
        {"product_id": "P007", "product_name": "PureDrop Mango Passion Blend", "brand": "PureDrop", "category": "Juice", "sub_category": "Mixed Juice", "pack_size_ml": 750, "unit_price": 4.99},
        {"product_id": "P008", "product_name": "PureDrop Cranberry Splash", "brand": "PureDrop", "category": "Juice", "sub_category": "Cranberry Juice", "pack_size_ml": 1000, "unit_price": 4.29},
        
        # Water
        {"product_id": "P009", "product_name": "HydroMax Spring Water", "brand": "HydroMax", "category": "Water", "sub_category": "Still Water", "pack_size_ml": 500, "unit_price": 0.99},
        {"product_id": "P010", "product_name": "HydroMax Spring Water Large", "brand": "HydroMax", "category": "Water", "sub_category": "Still Water", "pack_size_ml": 1500, "unit_price": 1.79},
        {"product_id": "P011", "product_name": "HydroMax Sparkling Lemon", "brand": "HydroMax", "category": "Water", "sub_category": "Sparkling Water", "pack_size_ml": 750, "unit_price": 1.99},
        {"product_id": "P012", "product_name": "HydroMax Alkaline Ph9+", "brand": "HydroMax", "category": "Water", "sub_category": "Enhanced Water", "pack_size_ml": 1000, "unit_price": 2.49},
        
        # Energy Drinks
        {"product_id": "P013", "product_name": "EnergyGo Original Alert", "brand": "EnergyGo", "category": "Energy Drinks", "sub_category": "Energy", "pack_size_ml": 250, "unit_price": 2.99},
        {"product_id": "P014", "product_name": "EnergyGo Sugar-Free Boost", "brand": "EnergyGo", "category": "Energy Drinks", "sub_category": "Energy", "pack_size_ml": 250, "unit_price": 3.19},
        {"product_id": "P015", "product_name": "EnergyGo Blue Raspberry Ice", "brand": "EnergyGo", "category": "Energy Drinks", "sub_category": "Energy", "pack_size_ml": 473, "unit_price": 4.49},
        {"product_id": "P016", "product_name": "EnergyGo Tropical Focus", "brand": "EnergyGo", "category": "Energy Drinks", "sub_category": "Nootropic", "pack_size_ml": 355, "unit_price": 3.79},
        
        # Dairy Drinks
        {"product_id": "P017", "product_name": "CreamyNectar Strawberry Shake", "brand": "CreamyNectar", "category": "Dairy Drinks", "sub_category": "Milkshake", "pack_size_ml": 330, "unit_price": 2.79},
        {"product_id": "P018", "product_name": "CreamyNectar Belgian Chocolate", "brand": "CreamyNectar", "category": "Dairy Drinks", "sub_category": "Flavored Milk", "pack_size_ml": 330, "unit_price": 2.89},
        {"product_id": "P019", "product_name": "CreamyNectar Vanilla Cold Brew", "brand": "CreamyNectar", "category": "Dairy Drinks", "sub_category": "Coffee Milk", "pack_size_ml": 400, "unit_price": 3.49},
        {"product_id": "P020", "product_name": "CreamyNectar High Protein Shake", "brand": "CreamyNectar", "category": "Dairy Drinks", "sub_category": "Protein Drink", "pack_size_ml": 500, "unit_price": 4.29}
    ]

    with open("data_generation/data/products.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=products[0].keys())
        writer.writeheader()
        writer.writerows(products)
    print("Generated products.csv (20 products)")

    # 2. Store Master
    regions = {
        "North": ["New York", "Chicago", "Boston", "Detroit", "Philadelphia"],
        "South": ["Atlanta", "Miami", "Dallas", "Houston", "Charlotte"],
        "East": ["Washington DC", "Baltimore", "Pittsburgh", "Richmond", "Newark"],
        "West": ["Los Angeles", "Seattle", "Denver", "Phoenix", "San Francisco"]
    }
    store_formats = ["Supermarket", "Hypermarket", "Convenience", "Wholesale"]
    
    stores = []
    store_counter = 1
    for region, cities in regions.items():
        for i in range(10): # 10 stores per region = 40 stores
            store_format = random.choices(
                store_formats, 
                weights=[0.4, 0.2, 0.3, 0.1], 
                k=1
            )[0]
            city = random.choice(cities)
            store_id = f"S{store_counter:03d}"
            store_name = f"BevMart {store_format} {city} #{i+1}"
            stores.append({
                "store_id": store_id,
                "store_name": store_name,
                "city": city,
                "region": region,
                "store_format": store_format
            })
            store_counter += 1

    with open("data_generation/data/stores.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=stores[0].keys())
        writer.writeheader()
        writer.writerows(stores)
    print("Generated stores.csv (40 stores)")

    # 3. Sales & Promotions & 4. Inventory
    # 24 weeks starting on 2026-01-05 (Monday)
    start_date = datetime.date(2026, 1, 5)
    weeks = [start_date + datetime.timedelta(weeks=w) for w in range(24)]
    
    sales_records = []
    inventory_records = []
    
    # Track inventory per store-product dynamically week-to-week
    # key: (store_id, product_id), value: closing_stock
    current_inventory = {}
    
    # Store formats have different sales volumes multipliers
    format_multipliers = {
        "Supermarket": 1.0,
        "Hypermarket": 1.8,
        "Convenience": 0.5,
        "Wholesale": 3.0
    }
    
    # Categories have baseline sales levels
    category_baselines = {
        "Carbonated Drinks": 80,
        "Juice": 40,
        "Water": 120,
        "Energy Drinks": 30,
        "Dairy Drinks": 25
    }

    # Generate records chronologically week by week
    for week_idx, week_date in enumerate(weeks):
        week_str = week_date.strftime("%Y-%m-%d")
        
        for store in stores:
            s_id = store["store_id"]
            s_format = store["store_format"]
            s_mult = format_multipliers[s_format]
            
            for prod in products:
                p_id = prod["product_id"]
                p_cat = prod["category"]
                p_price = prod["unit_price"]
                
                # Determine baseline sales
                base = category_baselines[p_cat]
                # Scale by store size/format
                base_sales = int(base * s_mult * random.uniform(0.8, 1.2))
                
                # Promotion logic
                # 8% chance of promotion for any product-store in a week
                has_promo = random.random() < 0.08
                promo_type = None
                discount_pct = 0.0
                promo_flag = False
                
                if has_promo:
                    promo_flag = True
                    # BOGO, Price Cut, Bundle, Display Feature
                    promo_type = random.choice(["BOGO", "Price Cut", "Bundle", "Display Feature"])
                    if promo_type == "BOGO":
                        # Buy One Get One is essentially 50% discount on 2 units, double baseline volume
                        discount_pct = 0.50
                        volume_mult = random.uniform(3.0, 4.5)
                    elif promo_type == "Price Cut":
                        discount_pct = round(random.choice([0.10, 0.15, 0.20, 0.25]), 2)
                        volume_mult = random.uniform(1.8, 2.8)
                    elif promo_type == "Bundle":
                        discount_pct = round(random.choice([0.15, 0.20]), 2)
                        volume_mult = random.uniform(1.5, 2.2)
                    else: # Display Feature (no or low discount, but high placement)
                        discount_pct = round(random.choice([0.0, 0.05, 0.10]), 2)
                        volume_mult = random.uniform(1.3, 1.8)
                    
                    units_sold = int(base_sales * volume_mult)
                else:
                    units_sold = int(base_sales * random.uniform(0.9, 1.1))
                
                # Capping units sold based on stock is handled in inventory loop
                # Let's check opening stock
                inv_key = (s_id, p_id)
                if week_idx == 0:
                    # Initial stock represents roughly 3-4 weeks of base sales
                    opening_stock = int(base * s_mult * random.uniform(3.0, 4.5))
                else:
                    opening_stock = current_inventory[inv_key]
                
                # Units received replenishment logic
                # Order up to target level (approx 4 weeks of baseline sales)
                target_stock = int(base * s_mult * 4)
                if opening_stock < target_stock * 0.4:
                    # Stock is low, place a healthy replenishment
                    units_received = target_stock - opening_stock
                    # Add some lead time randomness
                    units_received = int(units_received * random.uniform(0.8, 1.2))
                else:
                    # Periodic small replenishment
                    units_received = int(base_sales * random.uniform(0.8, 1.2))
                
                # Check for stockout / capping sales
                available_stock = opening_stock + units_received
                stockout_flag = False
                
                # Introduce occasional supply chain failure (e.g. units_received was delayed or 0)
                # 2% chance of receiving 0 units
                if random.random() < 0.02:
                    units_received = 0
                    available_stock = opening_stock
                
                if units_sold > available_stock:
                    # Stockout occurs! Capped sales.
                    units_sold = available_stock
                    closing_stock = 0
                    stockout_flag = True
                else:
                    closing_stock = available_stock - units_sold
                    if closing_stock == 0:
                        stockout_flag = True
                
                # Save closing stock for next week
                current_inventory[inv_key] = closing_stock
                
                # Calculate revenue
                net_price = p_price * (1.0 - discount_pct)
                revenue = round(units_sold * net_price, 2)
                
                # Record Sales
                sales_records.append({
                    "week_start_date": week_str,
                    "product_id": p_id,
                    "store_id": s_id,
                    "units_sold": units_sold,
                    "revenue": revenue,
                    "promotion_flag": promo_flag,
                    "promotion_type": promo_type if promo_flag else "None",
                    "discount_pct": discount_pct
                })
                
                # Record Inventory
                inventory_records.append({
                    "week_start_date": week_str,
                    "product_id": p_id,
                    "store_id": s_id,
                    "opening_stock": opening_stock,
                    "units_received": units_received,
                    "units_sold": units_sold,
                    "closing_stock": closing_stock,
                    "stockout_flag": stockout_flag
                })

    # Save Sales
    with open("data_generation/data/sales.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=sales_records[0].keys())
        writer.writeheader()
        writer.writerows(sales_records)
    print(f"Generated sales.csv ({len(sales_records)} records)")

    # Save Inventory
    with open("data_generation/data/inventory.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=inventory_records[0].keys())
        writer.writeheader()
        writer.writerows(inventory_records)
    print(f"Generated inventory.csv ({len(inventory_records)} records)")

    # 5. Campaign Dataset
    campaigns = [
        {"campaign_id": "C001", "product_id": "P013", "campaign_name": "EnergyGo Unleash the Beast - Summer Kickoff", "spend": 12000.00, "base_roi": 2.4},
        {"campaign_id": "C002", "product_id": "P014", "campaign_name": "Zero Guilt Sugar-Free Digital Ads", "spend": 5500.00, "base_roi": 1.9},
        {"campaign_id": "C003", "product_id": "P001", "campaign_name": "FizzCo Cola Back-to-School Combo", "spend": 15000.00, "base_roi": 1.7},
        {"campaign_id": "C004", "product_id": "P005", "campaign_name": "PureDrop Morning Freshness Billboards", "spend": 8000.00, "base_roi": 1.2},
        {"campaign_id": "C005", "product_id": "P015", "campaign_name": "EnergyGo Blue Ice TikTok Challenge", "spend": 9500.00, "base_roi": 3.1}, # viral campaign
        {"campaign_id": "C006", "product_id": "P009", "campaign_name": "HydroMax Stay Hydrated Marathon Sponsorship", "spend": 25000.00, "base_roi": 0.8}, # branding campaign, lower direct ROI
        {"campaign_id": "C007", "product_id": "P018", "campaign_name": "CreamyNectar Chocolate Treat YouTube Pre-rolls", "spend": 6000.00, "base_roi": 2.1},
        {"campaign_id": "C008", "product_id": "P011", "campaign_name": "HydroMax Sparkling Premium Print & Web", "spend": 4000.00, "base_roi": 1.4},
        {"campaign_id": "C009", "product_id": "P020", "campaign_name": "CreamyNectar Fit Shake Gym Sampling", "spend": 7500.00, "base_roi": 2.8}, # highly targeted
        {"campaign_id": "C010", "product_id": "P007", "campaign_name": "PureDrop Mango Island Escape Email Promo", "spend": 2000.00, "base_roi": 1.8},
        {"campaign_id": "C011", "product_id": "P003", "campaign_name": "FizzCo Lemon Sparkle Picnic Radio Spots", "spend": 5000.00, "base_roi": 1.1},
        {"campaign_id": "C012", "product_id": "P016", "campaign_name": "EnergyGo Focus Mode Twitch Streamer Ads", "spend": 11000.00, "base_roi": 2.6},
        {"campaign_id": "C013", "product_id": "P002", "campaign_name": "FizzCo Zero Sugar Cola Gym Takeover", "spend": 13500.00, "base_roi": 1.6},
        {"campaign_id": "C014", "product_id": "P008", "campaign_name": "PureDrop Cranberry Holiday Feast Recipes", "spend": 7000.00, "base_roi": 2.2},
        {"campaign_id": "C015", "product_id": "P019", "campaign_name": "CreamyNectar Cold Brew Office Delivery Trial", "spend": 6500.00, "base_roi": 2.0}
    ]

    campaign_records = []
    for camp in campaigns:
        spend = camp["spend"]
        # Generate impressions based on spend ($10 CPM approx with noise)
        cpm = random.uniform(8.0, 12.0)
        impressions = int((spend / cpm) * 1000)
        
        # Clicks based on CTR (0.8% to 2.5% depending on campaign channels)
        ctr = random.uniform(0.008, 0.025)
        # EnergyGo Blue Ice (C005) has higher CTR (viral)
        if camp["campaign_id"] == "C005":
            ctr = random.uniform(0.04, 0.06)
        clicks = int(impressions * ctr)
        
        # Conversions based on conversion rate (1.5% to 4.5% of clicks)
        cvr = random.uniform(0.015, 0.045)
        conversions = int(clicks * cvr)
        
        # Attributed sales based on ROI
        roi = camp["base_roi"] * random.uniform(0.9, 1.1)
        attributed_sales = round(spend * roi, 2)
        
        campaign_records.append({
            "campaign_id": camp["campaign_id"],
            "product_id": camp["product_id"],
            "campaign_name": camp["campaign_name"],
            "spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "attributed_sales": attributed_sales
        })
        
    with open("data_generation/data/campaigns.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campaign_records[0].keys())
        writer.writeheader()
        writer.writerows(campaign_records)
    print(f"Generated campaigns.csv ({len(campaign_records)} records)")
    print("Synthetic data generation completed successfully!")

if __name__ == "__main__":
    generate_datasets()
