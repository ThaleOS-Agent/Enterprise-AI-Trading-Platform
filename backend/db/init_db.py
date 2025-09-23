import logging
from typing import List, Dict, Any
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from db.base import Base, engine, SessionLocal
from models.user import User
from models.asset import Asset, AssetType
from models.portfolio import Portfolio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initial data
def get_initial_assets() -> List[Dict[str, Any]]:
    """Return a list of initial assets to populate the database."""
    return [
        {"symbol": "BTC", "name": "Bitcoin", "asset_type": AssetType.CRYPTO, "current_price": 0.0},
        {"symbol": "ETH", "name": "Ethereum", "asset_type": AssetType.CRYPTO, "current_price": 0.0},
        {"symbol": "AAPL", "name": "Apple Inc.", "asset_type": AssetType.STOCK, "current_price": 0.0},
        {"symbol": "GOOGL", "name": "Alphabet Inc.", "asset_type": AssetType.STOCK, "current_price": 0.0},
        {"symbol": "GOLD", "name": "Gold", "asset_type": AssetType.COMMODITY, "current_price": 0.0},
        {"symbol": "SPY", "name": "S&P 500 ETF", "asset_type": AssetType.ETF, "current_price": 0.0},
    ]

def get_initial_users() -> List[Dict[str, Any]]:
    """Return a list of initial users to populate the database."""
    return [
        {
            "email": "admin@tradingplatform.com",
            "username": "admin",
            "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",  # password: secret
            "full_name": "Admin User",
            "is_superuser": True,
            "is_active": True,
            "account_balance": 100000.0,
            "available_balance": 100000.0,
        },
        {
            "email": "user@tradingplatform.com",
            "username": "user",
            "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",  # password: secret
            "full_name": "Regular User",
            "is_superuser": False,
            "is_active": True,
            "account_balance": 50000.0,
            "available_balance": 50000.0,
        },
    ]

def init_db(db: Session) -> None:
    """Initialize the database with initial data."""
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        # Add initial assets
        assets = get_initial_assets()
        for asset_data in assets:
            # Check if asset already exists
            existing_asset = db.query(Asset).filter(Asset.symbol == asset_data["symbol"]).first()
            if not existing_asset:
                db_asset = Asset(**asset_data)
                db.add(db_asset)
        
        # Add initial users
        users = get_initial_users()
        for user_data in users:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            if not existing_user:
                db_user = User(**user_data)
                db.add(db_user)
        
        db.commit()
        
        # Create default portfolios for users
        users = db.query(User).all()
        for user in users:
            portfolio = (
                db.query(Portfolio)
                .filter(Portfolio.user_id == user.id, Portfolio.is_default == True)
                .first()
            )
            if not portfolio:
                db_portfolio = Portfolio(
                    name="Default Portfolio",
                    description=f"Default portfolio for {user.username}",
                    is_default=True,
                    user_id=user.id,
                    total_value=user.account_balance,
                    total_invested=0.0,
                )
                db.add(db_portfolio)
        
        db.commit()
        logger.info("Database initialized successfully")
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Error initializing database: {e}")
        raise

async def init() -> None:
    """Initialize the database (async version for FastAPI's startup event)."""
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()

if __name__ == "__main__":
    # For direct execution (e.g., python -m db.init_db)
    db = SessionLocal()
    try:
        init_db(db)
        print("Database initialized successfully")
    except Exception as e:
        print(f"Error initializing database: {e}")
    finally:
        db.close()
