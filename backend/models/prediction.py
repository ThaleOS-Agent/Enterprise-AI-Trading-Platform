from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from db.base import Base

class PredictionStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELED = "canceled"
    FULFILLED = "fulfilled"

class ModelType(str, Enum):
    LSTM = "lstm"
    RANDOM_FOREST = "random_forest"
    XGBOOST = "xgboost"
    TRANSFORMER = "transformer"
    ENSEMBLE = "ensemble"

class TimeHorizon(str, Enum):
    SHORT_TERM = "1h"
    MEDIUM_TERM = "4h"
    LONG_TERM = "1d"
    SWING = "1w"
    POSITION = "1m"

class Prediction(Base):
    """
    Prediction model for storing ML model predictions.
    """
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    
    # Prediction identification
    prediction_id = Column(String, unique=True, index=True, nullable=False)
    
    # Asset and model information
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    symbol = Column(String, nullable=False)  # Denormalized for performance
    model_type = Column(SQLEnum(ModelType), nullable=False)
    model_version = Column(String, nullable=False)
    
    # Prediction details
    prediction = Column(JSON, nullable=False)  # Raw prediction output
    confidence = Column(Float, nullable=True)  # Model confidence score (0-1)
    time_horizon = Column(SQLEnum(TimeHorizon), default=TimeHorizon.MEDIUM_TERM)
    predicted_price = Column(Float, nullable=True)
    predicted_direction = Column(Float, nullable=True)  # -1 to 1, negative for down, positive for up
    
    # Time-related fields
    created_at = Column(DateTime, default=datetime.utcnow)
    prediction_timestamp = Column(DateTime, nullable=False)  # When prediction was made
    valid_until = Column(DateTime, nullable=False)  # When prediction expires
    
    # Status and metadata
    status = Column(SQLEnum(PredictionStatus), default=PredictionStatus.ACTIVE)
    metadata_ = Column("metadata", JSON, default=dict)
    
    # Relationships
    # asset = relationship("Asset", back_populates="predictions")
    # user = relationship("User", back_populates="predictions")
    
    def __repr__(self):
        return f"<Prediction {self.prediction_id} for {self.symbol} using {self.model_type}>"
    
    @property
    def is_active(self) -> bool:
        """Check if the prediction is currently active."""
        now = datetime.utcnow()
        return (
            self.status == PredictionStatus.ACTIVE and 
            self.prediction_timestamp <= now <= self.valid_until
        )
    
    def evaluate_accuracy(self, actual_price: float) -> Dict[str, Any]:
        """
        Evaluate the accuracy of the prediction against actual market data.
        
        Args:
            actual_price: The actual market price at the prediction's time horizon
            
        Returns:
            Dict containing evaluation metrics
        """
        if not self.predicted_price:
            return {
                "is_correct": None,
                "price_difference": None,
                "direction_accuracy": None,
                "confidence_score": self.confidence
            }
            
        price_difference = actual_price - self.predicted_price
        price_accuracy = 1 - (abs(price_difference) / actual_price) if actual_price > 0 else 0
        
        # Determine direction accuracy
        if actual_price > self.predicted_price and self.predicted_direction > 0:
            direction_accuracy = 1
        elif actual_price < self.predicted_price and self.predicted_direction < 0:
            direction_accuracy = 1
        elif actual_price == self.predicted_price:
            direction_accuracy = 1
        else:
            direction_accuracy = 0
            
        # Update prediction status
        self.status = PredictionStatus.FULFILLED
        
        return {
            "is_correct": direction_accuracy == 1,
            "price_difference": price_difference,
            "price_accuracy": max(0, min(1, price_accuracy)),
            "direction_accuracy": direction_accuracy,
            "confidence_score": self.confidence,
            "actual_price": actual_price,
            "predicted_price": self.predicted_price,
            "timestamp": datetime.utcnow()
        }
