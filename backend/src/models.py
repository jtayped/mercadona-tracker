from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, ForeignKey, Index
from sqlalchemy.orm import declarative_base, relationship
import uuid

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    is_pack = Column(Boolean, default=False)
    alcohol_by_volume = Column(String)
    iva = Column(Float)
    description = Column(String)
    thumbnail = Column(String)
    
    # Relationship to histories
    histories = relationship("PriceHistory", back_populates="product", cascade="all, delete-orphan")

class PriceHistory(Base):
    __tablename__ = 'price_history'
    
    # We must include the partition column (timestamp) in the primary key for TimescaleDB
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime(timezone=False), primary_key=True, nullable=False)
    
    product_id = Column(String, ForeignKey('products.id'), nullable=False)
    
    unit_price = Column(Float)
    previous_price = Column(Float)
    bulk_price = Column(Float)
    weight = Column(String)
    is_discounted = Column(Boolean, default=False)
    warehouse_origin = Column(String)

    # Relationship back to product
    product = relationship("Product", back_populates="histories")

# Index on product_id for fast lookups by your future backend
Index('ix_price_history_product_id', PriceHistory.product_id)
