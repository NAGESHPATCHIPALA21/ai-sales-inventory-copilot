-- DDL Schema for AI Sales & Inventory Copilot (PostgreSQL Compatible)

-- Drop tables if they exist
DROP TABLE IF EXISTS campaigns CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS sales CASCADE;
DROP TABLE IF EXISTS stores CASCADE;
DROP TABLE IF EXISTS products CASCADE;

-- 1. Product Master Table
CREATE TABLE products (
    product_id VARCHAR(10) PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    brand VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL,
    sub_category VARCHAR(50) NOT NULL,
    pack_size_ml INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL
);

-- 2. Store Master Table
CREATE TABLE stores (
    store_id VARCHAR(10) PRIMARY KEY,
    store_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    region VARCHAR(50) NOT NULL,
    store_format VARCHAR(50) NOT NULL
);

-- 3. Sales & Promotions Table
CREATE TABLE sales (
    sales_id SERIAL PRIMARY KEY,
    week_start_date DATE NOT NULL,
    product_id VARCHAR(10) NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    store_id VARCHAR(10) NOT NULL REFERENCES stores(store_id) ON DELETE CASCADE,
    units_sold INT NOT NULL CHECK (units_sold >= 0),
    revenue DECIMAL(12, 2) NOT NULL CHECK (revenue >= 0),
    promotion_flag BOOLEAN NOT NULL DEFAULT FALSE,
    promotion_type VARCHAR(50),
    discount_pct DECIMAL(5, 2) DEFAULT 0.00 CHECK (discount_pct >= 0.00 AND discount_pct <= 1.00)
);

-- 4. Inventory Table
CREATE TABLE inventory (
    inventory_id SERIAL PRIMARY KEY,
    week_start_date DATE NOT NULL,
    product_id VARCHAR(10) NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    store_id VARCHAR(10) NOT NULL REFERENCES stores(store_id) ON DELETE CASCADE,
    opening_stock INT NOT NULL CHECK (opening_stock >= 0),
    units_received INT NOT NULL CHECK (units_received >= 0),
    units_sold INT NOT NULL CHECK (units_sold >= 0),
    closing_stock INT NOT NULL CHECK (closing_stock >= 0),
    stockout_flag BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_closing_stock CHECK (closing_stock = opening_stock + units_received - units_sold)
);

-- 5. Campaign Dataset Table
CREATE TABLE campaigns (
    campaign_id VARCHAR(10) PRIMARY KEY,
    product_id VARCHAR(10) NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    campaign_name VARCHAR(150) NOT NULL,
    spend DECIMAL(12, 2) NOT NULL CHECK (spend >= 0),
    impressions INT NOT NULL CHECK (impressions >= 0),
    clicks INT NOT NULL CHECK (clicks >= 0),
    conversions INT NOT NULL CHECK (conversions >= 0),
    attributed_sales DECIMAL(12, 2) NOT NULL CHECK (attributed_sales >= 0)
);

-- Performance & Query Optimization Indexes
CREATE INDEX idx_sales_week ON sales(week_start_date);
CREATE INDEX idx_sales_prod_store ON sales(product_id, store_id);
CREATE INDEX idx_sales_promo ON sales(promotion_flag);

CREATE INDEX idx_inventory_week ON inventory(week_start_date);
CREATE INDEX idx_inventory_prod_store ON inventory(product_id, store_id);
CREATE INDEX idx_inventory_stockout ON inventory(stockout_flag);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_stores_region ON stores(region);
CREATE INDEX idx_campaigns_product ON campaigns(product_id);
