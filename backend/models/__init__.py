"""
Models package for the Enterprise AI Trading Platform.

This package contains all the database models used in the application.
"""

# Import all models to ensure they are registered with SQLAlchemy
from .user import User
from .asset import Asset, AssetType
from .trade import Trade, TradeType, OrderType, OrderStatus
from .prediction import Prediction, PredictionStatus, ModelType, TimeHorizon
from .portfolio import Portfolio
from .holding import Holding

# Create a list of all models for easy iteration and metadata operations
__all__ = [
    'User',
    'Asset', 'AssetType',
    'Trade', 'TradeType', 'OrderType', 'OrderStatus',
    'Prediction', 'PredictionStatus', 'ModelType', 'TimeHorizon',
    'Portfolio',
    'Holding'
]
