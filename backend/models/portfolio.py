from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from db.base import Base

class Portfolio(Base):
    """
    Portfolio model representing a user's investment portfolio.
    """
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    
    # Portfolio identification
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    is_default = Column(Boolean, default=False)
    
    # Ownership
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Portfolio metrics (denormalized for performance)
    total_value = Column(Numeric(24, 8), default=0.0)
    total_invested = Column(Numeric(24, 8), default=0.0)
    total_profit_loss = Column(Numeric(24, 8), default=0.0)
    total_profit_loss_percentage = Column(Float, default=0.0)
    
    # Allocation
    allocation = Column(JSON, default=dict)  # Asset class allocation
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_rebalanced = Column(DateTime, nullable=True)
    
    # Relationships
    # user = relationship("User", back_populates="portfolios")
    # holdings = relationship("Holding", back_populates="portfolio", cascade="all, delete-orphan")
    # transactions = relationship("Transaction", back_populates="portfolio")
    
    def __repr__(self):
        return f"<Portfolio {self.name} (User {self.user_id})>"
    
    def update_metrics(self):
        """
        Update portfolio metrics based on current holdings.
        This should be called after any changes to holdings.
        """
        from sqlalchemy import select, func
        from models.holding import Holding
        
        # This would be implemented to calculate metrics based on holdings
        # For now, it's a placeholder
        pass
    
    def get_holdings_value(self) -> Dict[str, float]:
        """
        Calculate the current value of all holdings in the portfolio.
        
        Returns:
            Dict with total value and breakdown by asset
        """
        # This would be implemented to calculate current holdings value
        # For now, return a placeholder
        return {
            "total_value": float(self.total_value),
            "breakdown": {}
        }
    
    def rebalance(self, target_allocation: Dict[str, float]):
        """
        Rebalance the portfolio to match the target allocation.
        
        Args:
            target_allocation: Dictionary of asset symbols to target percentages
        """
        # This would implement the rebalancing logic
        # For now, just update the allocation and timestamp
        self.allocation = target_allocation
        self.last_rebalanced = datetime.utcnow()
        
    def get_performance(self, period: str = "1y") -> Dict:
        """
        Get portfolio performance metrics for the specified period.
        
        Args:
            period: Time period to analyze (e.g., '1m', '3m', '1y', 'all')
            
        Returns:
            Dict with performance metrics
        """
        # This would calculate performance metrics
        # For now, return a placeholder
        return {
            "period": period,
            "return": 0.0,
            "volatility": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown": 0.0,
            "start_date": None,
            "end_date": None
        }
