from fastapi import APIRouter

from core.config import settings

api_router = APIRouter()

# Import and include all API endpoints here
# Example:
# from .endpoints import auth, users, trades, predictions
# api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
# api_router.include_router(users.router, prefix="/users", tags=["Users"])
# api_router.include_router(trades.router, prefix="/trades", tags=["Trades"])
# api_router.include_router(predictions.router, prefix="/predictions", tags=["Predictions"])
