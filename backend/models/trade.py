from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from db.base import Base

class TradeType(str, Enum):
    BUY = "buy"
    SELL = "sell"

class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"

class OrderStatus(str, Enum):
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELED = "canceled"
    REJECTED = "rejected"
    EXPIRED = "expired"

class Trade(Base):
    """
    Trade model representing a single trade execution.
    """
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, index=True)
    
    # Trade identification
    trade_id = Column(String, unique=True, index=True, nullable=False)
    order_id = Column(String, index=True, nullable=False)
    
    # Trade details
    trade_type = Column(SQLEnum(TradeType), nullable=False)
    order_type = Column(SQLEnum(OrderType), default=OrderType.MARKET)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.OPEN)
    
    # Asset information
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    symbol = Column(String, nullable=False)  # Denormalized for performance
    
    # Quantities and prices
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)  # Price per unit
    total_cost = Column(Float, nullable=False)  # quantity * price + fees
    fee = Column(Float, default=0.0)  # Trading fee
    fee_currency = Column(String(3), default="USD")
    
    # User who made the trade
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    executed_at = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    
    # Additional metadata
    metadata_ = Column("metadata", JSON, default=dict)
    
    # Relationships
    # asset = relationship("Asset", back_populates="trades")
    # user = relationship("User", back_populates="trades")
    
    def __repr__(self):
        return f"<Trade {self.trade_id} {self.trade_type} {self.symbol} x{self.quantity} @ {self.price}>"
    
    @property
    def is_open(self) -> bool:
        """Check if the trade is still open."""
        return self.status in [OrderStatus.OPEN, OrderStatus.PARTIALLY_FILLED]
    
    @property
    def is_closed(self) -> bool:
        """Check if the trade is closed."""
        return not self.is_open
    
    def calculate_pnl(self, current_price: float = None) -> dict:
        """
        Calculate profit/loss for the trade.
        
        Args:
            current_price: Current market price of the asset
            
        Returns:
            dict: Dictionary containing PnL information
        """
        if current_price is None:
            current_price = self.price
            
        if self.trade_type == TradeType.BUY:
            pnl = (current_price - self.price) * self.quantity
        else:  # SELL
            pnl = (self.price - current_price) * self.quantity
            
        pnl_percentage = (pnl / (self.quantity * self.price)) * 100 if self.price > 0 else 0
        
        return {
            "pnl": pnl,
            "pnl_percentage": pnl_percentage,
            "current_price": current_price,
            "entry_price": self.price,
            "quantity": self.quantity,
            "trade_type": self.trade_type,
            "is_profitable": pnl > 0
        }
