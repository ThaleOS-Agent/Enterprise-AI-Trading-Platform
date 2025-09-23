from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, JSON, ForeignKey
from sqlalchemy.orm import relationship
from db.base import Base

class AssetType(str, Enum):
    CRYPTO = "crypto"
    STOCK = "stock"
    FOREX = "forex"
    COMMODITY = "commodity"
    INDEX = "index"
    ETF = "etf"

class Asset(Base):
    """
    Asset model representing tradable financial instruments.
    """
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    asset_type = Column(Enum(AssetType), nullable=False)
    exchange = Column(String, nullable=True)
    currency = Column(String(3), default="USD")
    is_active = Column(Boolean, default=True)
    current_price = Column(Float, nullable=True)
    price_updated_at = Column(DateTime, nullable=True)
    
    # Additional metadata
    metadata_ = Column("metadata", JSON, default=dict)
    
    # Price history and statistics
    daily_volume = Column(Float, default=0.0)
    market_cap = Column(Float, nullable=True)
    high_24h = Column(Float, nullable=True)
    low_24h = Column(Float, nullable=True)
    price_change_24h = Column(Float, nullable=True)
    price_change_percentage_24h = Column(Float, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    # trades = relationship("Trade", back_populates="asset")
    # predictions = relationship("Prediction", back_populates="asset")
    
    def __repr__(self):
        return f"<Asset {self.symbol} ({self.name})>"
    
    @property
    def formatted_price(self) -> str:
        """Return formatted price with currency symbol."""
        if self.current_price is None:
            return "N/A"
        return f"{self.currency} {self.current_price:,.2f}"
    
    def update_price(self, new_price: float, timestamp: datetime = None):
        """Update the asset's price and related metrics."""
        if self.current_price is not None and new_price != self.current_price:
            price_change = new_price - self.current_price
            self.price_change_24h = price_change
            if self.current_price > 0:
                self.price_change_percentage_24h = (price_change / self.current_price) * 100
            
        self.current_price = new_price
        self.price_updated_at = timestamp or datetime.utcnow()
        
        # Update high/low if needed
        if self.high_24h is None or new_price > self.high_24h:
            self.high_24h = new_price
        if self.low_24h is None or new_price < self.low_24h:
            self.low_24h = new_price
