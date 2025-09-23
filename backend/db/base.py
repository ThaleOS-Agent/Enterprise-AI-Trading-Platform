from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import settings

# Create SQLAlchemy engine
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    pool_pre_ping=True,
    pool_size=20,  # Adjust based on your needs
    max_overflow=10,
    pool_recycle=3600  # Recycle connections after 1 hour
)

# Create a SessionLocal class for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a Base class for declarative model definitions
Base = declarative_base()

# Import all models to ensure they are registered with SQLAlchemy
# This must be done after Base is defined but before creating tables
from models.user import User
from models.asset import Asset, AssetType
from models.trade import Trade, TradeType, OrderType, OrderStatus
from models.prediction import Prediction, PredictionStatus, ModelType, TimeHorizon
from models.portfolio import Portfolio
from models.holding import Holding

def get_db():
    """
    Dependency function that yields database sessions.
    
    Yields:
        Session: A database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Initialize the database by creating all tables.
    
    This should be called during application startup.
    """
    Base.metadata.create_all(bind=engine)

# Make metadata available for migrations
metadata = Base.metadata
