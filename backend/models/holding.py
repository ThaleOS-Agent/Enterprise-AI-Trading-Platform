from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Numeric, Boolean
from sqlalchemy.orm import relationship
from db.base import Base

class Holding(Base):
    """
    Holding model representing a position in a specific asset within a portfolio.
    """
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    
    # Identification
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    symbol = Column(String, nullable=False)  # Denormalized for performance
    
    # Position details
    quantity = Column(Numeric(36, 18), default=0.0)  # For crypto, can have many decimal places
    average_buy_price = Column(Numeric(36, 18), default=0.0)
    total_cost_basis = Column(Numeric(36, 18), default=0.0)  # quantity * average_buy_price
    
    # Current metrics
    current_price = Column(Numeric(36, 18), nullable=True)
    current_value = Column(Numeric(36, 18), default=0.0)  # quantity * current_price
    profit_loss = Column(Numeric(36, 18), default=0.0)  # current_value - total_cost_basis
    profit_loss_percentage = Column(Float, default=0.0)  # (profit_loss / total_cost_basis) * 100
    
    # Allocation
    allocation_percentage = Column(Float, default=0.0)  # % of portfolio value
    target_allocation = Column(Float, nullable=True)  # Target % of portfolio
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_transaction_at = Column(DateTime, nullable=True)
    
    # Relationships
    # portfolio = relationship("Portfolio", back_populates="holdings")
    # asset = relationship("Asset")
    # transactions = relationship("Transaction", back_populates="holding")
    
    def __repr__(self):
        return f"<Holding {self.symbol} x{self.quantity} @ {self.average_buy_price}>"
    
    def update_metrics(self, current_price: float):
        """
        Update holding metrics based on current price.
        
        Args:
            current_price: Current market price of the asset
        """
        self.current_price = current_price
        self.current_value = float(self.quantity) * float(current_price)
        self.profit_loss = self.current_value - float(self.total_cost_basis)
        
        if float(self.total_cost_basis) > 0:
            self.profit_loss_percentage = (float(self.profit_loss) / float(self.total_cost_basis)) * 100
        else:
            self.profit_loss_percentage = 0.0
        
        self.updated_at = datetime.utcnow()
    
    def add_to_position(self, quantity: float, price: float, fee: float = 0.0):
        """
        Add to an existing position.
        
        Args:
            quantity: Quantity to add (positive for buy, negative for sell)
            price: Price per unit
            fee: Transaction fee
        """
        if quantity == 0:
            return
            
        total_cost = (quantity * price) + fee
        
        if quantity > 0:  # Buying more
            new_quantity = float(self.quantity) + quantity
            if new_quantity == 0:
                self.average_buy_price = 0
                self.total_cost_basis = 0
            else:
                self.average_buy_price = (
                    (float(self.quantity) * float(self.average_buy_price)) + (quantity * price)
                ) / new_quantity
                self.total_cost_basis += total_cost
                self.quantity = new_quantity
        else:  # Selling
            if abs(quantity) > float(self.quantity):
                raise ValueError("Cannot sell more than current position")
            self.quantity = float(self.quantity) + quantity  # quantity is negative
            self.total_cost_basis = float(self.total_cost_basis) * (float(self.quantity) / (float(self.quantity) - quantity))
            
        self.last_transaction_at = datetime.utcnow()
        
        # Update current metrics
        if self.current_price is not None:
            self.update_metrics(self.current_price)
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Calculate and return performance metrics for the holding.
        
        Returns:
            Dictionary with performance metrics
        """
        if self.current_price is None:
            return {
                "current_value": 0.0,
                "profit_loss": 0.0,
                "profit_loss_percentage": 0.0,
                "unrealized_gains": 0.0,
                "return_on_investment": 0.0,
                "current_price": 0.0
            }
            
        return {
            "current_value": float(self.current_value),
            "profit_loss": float(self.profit_loss),
            "profit_loss_percentage": float(self.profit_loss_percentage),
            "unrealized_gains": float(self.profit_loss),  # Same as profit_loss for now
            "return_on_investment": (
                (float(self.current_value) - float(self.total_cost_basis)) / 
                float(self.total_cost_basis) * 100 if float(self.total_cost_basis) > 0 else 0.0
            ),
            "current_price": float(self.current_price),
            "average_buy_price": float(self.average_buy_price),
            "quantity": float(self.quantity)
        }
