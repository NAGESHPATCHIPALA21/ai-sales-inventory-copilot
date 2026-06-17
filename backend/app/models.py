from sqlalchemy import Column, String, Integer, Numeric, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Product(Base):
    __tablename__ = "products"
    
    product_id = Column(String(10), primary_key=True)
    product_name = Column(String(100), nullable=False)
    brand = Column(String(50), nullable=False)
    category = Column(String(50), nullable=False)
    sub_category = Column(String(50), nullable=False)
    pack_size_ml = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    
    sales = relationship("Sales", back_populates="product", cascade="all, delete-orphan")
    inventory = relationship("Inventory", back_populates="product", cascade="all, delete-orphan")
    campaigns = relationship("Campaign", back_populates="product", cascade="all, delete-orphan")

class Store(Base):
    __tablename__ = "stores"
    
    store_id = Column(String(10), primary_key=True)
    store_name = Column(String(100), nullable=False)
    city = Column(String(50), nullable=False)
    region = Column(String(50), nullable=False)
    store_format = Column(String(50), nullable=False)
    
    sales = relationship("Sales", back_populates="store", cascade="all, delete-orphan")
    inventory = relationship("Inventory", back_populates="store", cascade="all, delete-orphan")

class Sales(Base):
    __tablename__ = "sales"
    
    sales_id = Column(Integer, primary_key=True, autoincrement=True)
    week_start_date = Column(Date, nullable=False)
    product_id = Column(String(10), ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    store_id = Column(String(10), ForeignKey("stores.store_id", ondelete="CASCADE"), nullable=False)
    units_sold = Column(Integer, nullable=False)
    revenue = Column(Numeric(12, 2), nullable=False)
    promotion_flag = Column(Boolean, nullable=False, default=False)
    promotion_type = Column(String(50))
    discount_pct = Column(Numeric(5, 2), default=0.00)
    
    product = relationship("Product", back_populates="sales")
    store = relationship("Store", back_populates="sales")

class Inventory(Base):
    __tablename__ = "inventory"
    
    inventory_id = Column(Integer, primary_key=True, autoincrement=True)
    week_start_date = Column(Date, nullable=False)
    product_id = Column(String(10), ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    store_id = Column(String(10), ForeignKey("stores.store_id", ondelete="CASCADE"), nullable=False)
    opening_stock = Column(Integer, nullable=False)
    units_received = Column(Integer, nullable=False)
    units_sold = Column(Integer, nullable=False)
    closing_stock = Column(Integer, nullable=False)
    stockout_flag = Column(Boolean, nullable=False, default=False)
    
    product = relationship("Product", back_populates="inventory")
    store = relationship("Store", back_populates="inventory")

class Campaign(Base):
    __tablename__ = "campaigns"
    
    campaign_id = Column(String(10), primary_key=True)
    product_id = Column(String(10), ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    campaign_name = Column(String(150), nullable=False)
    spend = Column(Numeric(12, 2), nullable=False)
    impressions = Column(Integer, nullable=False)
    clicks = Column(Integer, nullable=False)
    conversions = Column(Integer, nullable=False)
    attributed_sales = Column(Numeric(12, 2), nullable=False)
    
    product = relationship("Product", back_populates="campaigns")
