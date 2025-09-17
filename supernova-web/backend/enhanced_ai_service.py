"""
SuperNova Web - Enhanced AI Trading Service
===========================================

This enhances your existing ai_trading_service.py with:
- User authentication and management
- Payment processing (Stripe)
- Usage tracking and rate limiting
- Multi-tenant support for web users

Your desktop app continues working unchanged!
"""

import os
import jwt
import time
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
import bcrypt
import stripe
import redis
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Import your existing AI service
import sys
sys.path.append('..')  # Point to your existing backend
try:
    from backend.ai_trading_service import AITradingService, AIAnalysisRequest, AITradingResponse
    ORIGINAL_AI_AVAILABLE = True
except ImportError:
    ORIGINAL_AI_AVAILABLE = False
    print("⚠️  Original AI service not found - using mock mode")

# Provide fallbacks if original AI models are unavailable
if not ORIGINAL_AI_AVAILABLE:
    try:
        AIAnalysisRequest  # type: ignore[name-defined]
        AITradingResponse  # type: ignore[name-defined]
    except Exception:
        from pydantic import BaseModel

        class AIAnalysisRequest(BaseModel):
            query: str | None = None
            symbol: str | None = None
            timeframe: str | None = None
            portfolio_value: float | None = None
            risk_tolerance: str | None = None
            analysis_type: str | None = None

        class AIInsight(BaseModel):
            type: str = "analysis"
            confidence: float = 0.0
            symbol: str | None = None
            message: str = ""
            data: dict = {}
            timestamp: str | None = None

        class AITradingResponse(BaseModel):
            success: bool = True
            recommendation: str | None = None
            error: str | None = None
            analysis_time_ms: int | None = None
            insights: list[AIInsight] | None = None

# Settings and logging
from .settings import get_settings
settings = get_settings()

# Basic logging setup (console-only)
_root_logger = logging.getLogger()
if not _root_logger.handlers:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format='%(asctime)s [%(levelname)s] %(name)s -> %(message)s',
    )

# Configuration
JWT_SECRET = settings.jwt_secret
STRIPE_SECRET_KEY = settings.stripe_secret_key
DATABASE_URL = settings.database_url
REDIS_URL = settings.redis_url

# Initialize external services
stripe.api_key = STRIPE_SECRET_KEY
try:
    redis_client = redis.from_url(REDIS_URL, decode_responses=True)
except Exception as e:
    logging.getLogger(__name__).warning(f"Failed to connect to Redis at {REDIS_URL}: {e}")
    redis_client = None

# Database setup
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# User subscription tiers
class SubscriptionTier(str, Enum):
    FREE = "free"
    WEB_PRO = "web_pro"
    DESKTOP_PRO = "desktop_pro"
    ENTERPRISE = "enterprise"

# Database Models
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    subscription_tier = Column(String, default=SubscriptionTier.FREE)
    subscription_id = Column(String, nullable=True)  # Stripe subscription ID
    monthly_queries_used = Column(Integer, default=0)
    queries_reset_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    preferences = Column(JSON, default=lambda: {})

class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    endpoint = Column(String)
    query_type = Column(String)
    response_time_ms = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    success = Column(Boolean, default=True)
    metadata = Column(JSON, default=lambda: {})

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models for API
class UserRegistration(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: str
    subscription_tier: str
    monthly_queries_used: int
    queries_remaining: int
    created_at: datetime

class SubscriptionUpgrade(BaseModel):
    tier: SubscriptionTier
    payment_method_id: str

class EnhancedAnalysisRequest(AIAnalysisRequest):
    """Extended analysis request with user context"""
    user_tier: Optional[str] = None
    priority: Optional[str] = "normal"  # normal, high, enterprise

# Usage limits by tier
TIER_LIMITS = {
    SubscriptionTier.FREE: {
        "monthly_queries": 50,
        "real_time_data": False,
        "advanced_agents": False,
        "export_data": False,
        "priority": "low"
    },
    SubscriptionTier.WEB_PRO: {
        "monthly_queries": -1,  # Unlimited
        "real_time_data": True,
        "advanced_agents": True,
        "export_data": True,
        "priority": "normal"
    },
    SubscriptionTier.DESKTOP_PRO: {
        "monthly_queries": -1,  # Unlimited
        "real_time_data": True,
        "advanced_agents": True,
        "export_data": True,
        "priority": "high",
        "desktop_access": True
    },
    SubscriptionTier.ENTERPRISE: {
        "monthly_queries": -1,  # Unlimited
        "real_time_data": True,
        "advanced_agents": True,
        "export_data": True,
        "priority": "enterprise",
        "desktop_access": True,
        "white_label": True,
        "custom_integrations": True
    }
}

# Pricing
TIER_PRICING = {
    SubscriptionTier.WEB_PRO: {"price": 2900, "name": "Web Pro"},  # $29.00
    SubscriptionTier.DESKTOP_PRO: {"price": 9900, "name": "Desktop Pro"},  # $99.00
    SubscriptionTier.ENTERPRISE: {"price": 29900, "name": "Enterprise"}  # $299.00
}

class SuperNovaWebService:
    """Enhanced AI Trading Service with web capabilities"""

    def __init__(self):
        # Initialize your existing AI service
        if ORIGINAL_AI_AVAILABLE:
            self.ai_service = AITradingService()
        else:
            self.ai_service = None

        self.security = HTTPBearer()

    def get_db(self):
        """Database dependency"""
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def hash_password(self, password: str) -> str:
        """Hash password for storage"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    def create_jwt_token(self, user_id: int, email: str) -> str:
        """Create JWT token for user"""
        payload = {
            "user_id": user_id,
            "email": email,
            "exp": datetime.utcnow() + timedelta(days=30),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    def verify_jwt_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token has expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")

    async def get_current_user(self,
                              credentials: HTTPAuthorizationCredentials = Security(HTTPBearer()),
                              db: Session = Depends(get_db)) -> User:
        """Get current authenticated user"""
        try:
            payload = self.verify_jwt_token(credentials.credentials)
            user = db.query(User).filter(User.id == payload["user_id"]).first()
            if not user:
                raise HTTPException(status_code=401, detail="User not found")
            return user
        except Exception as e:
            raise HTTPException(status_code=401, detail="Authentication failed")

    async def check_usage_limits(self, user: User, db: Session) -> bool:
        """Check if user has exceeded usage limits"""
        limits = TIER_LIMITS.get(user.subscription_tier, TIER_LIMITS[SubscriptionTier.FREE])

        # Check if we need to reset monthly counter
        if datetime.utcnow() >= user.queries_reset_date:
            user.monthly_queries_used = 0
            user.queries_reset_date = datetime.utcnow() + timedelta(days=30)
            db.commit()

        # Check limits
        if limits["monthly_queries"] != -1:  # -1 means unlimited
            if user.monthly_queries_used >= limits["monthly_queries"]:
                return False

        return True

    async def log_usage(self, user_id: int, endpoint: str, query_type: str,
                       response_time_ms: float, success: bool, db: Session):
        """Log API usage for analytics"""
        usage_log = UsageLog(
            user_id=user_id,
            endpoint=endpoint,
            query_type=query_type,
            response_time_ms=response_time_ms,
            success=success,
            timestamp=datetime.utcnow()
        )
        db.add(usage_log)
        db.commit()

    async def create_stripe_subscription(self, user: User, tier: SubscriptionTier,
                                       payment_method_id: str) -> str:
        """Create Stripe subscription"""
        try:
            # Create customer if doesn't exist
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name,
                payment_method=payment_method_id
            )

            # Attach payment method
            stripe.PaymentMethod.attach(
                payment_method_id,
                customer=customer.id
            )

            # Create subscription
            subscription = stripe.Subscription.create(
                customer=customer.id,
                items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': f'SuperNova AI {TIER_PRICING[tier]["name"]}',
                            'description': f'Monthly subscription to SuperNova AI {tier.value}'
                        },
                        'unit_amount': TIER_PRICING[tier]["price"],
                        'recurring': {
                            'interval': 'month'
                        }
                    }
                }],
                default_payment_method=payment_method_id
            )

            return subscription.id

        except stripe.error.StripeError as e:
            raise HTTPException(status_code=400, detail=f"Payment failed: {str(e)}")

    async def enhanced_ai_analysis(self, request: EnhancedAnalysisRequest,
                                  user: User, db: Session) -> AITradingResponse:
        """Enhanced AI analysis with user context and rate limiting"""
        start_time = time.time()

        try:
            # Check usage limits
            if not await self.check_usage_limits(user, db):
                raise HTTPException(
                    status_code=429,
                    detail=f"Monthly query limit exceeded. Upgrade to {SubscriptionTier.WEB_PRO} for unlimited queries."
                )

            # Set priority based on subscription tier
            user_limits = TIER_LIMITS[user.subscription_tier]
            request.user_tier = user.subscription_tier
            request.priority = user_limits["priority"]

            # Call your existing AI service
            if self.ai_service and ORIGINAL_AI_AVAILABLE:
                # Convert to your existing request format
                original_request = AIAnalysisRequest(
                    query=request.query,
                    symbol=request.symbol,
                    timeframe=request.timeframe,
                    portfolio_value=request.portfolio_value,
                    risk_tolerance=request.risk_tolerance,
                    analysis_type=request.analysis_type
                )

                # Use your existing comprehensive analysis
                result = await self.ai_service.analyze_market_comprehensive(original_request)

                # Enhance result based on user tier
                if not user_limits["real_time_data"]:
                    # Add delay disclaimer for free users
                    if result.insights:
                        result.insights[0].message += " (Data delayed 15 minutes on free tier)"

                # Update usage counter
                user.monthly_queries_used += 1
                db.commit()

                # Log usage
                response_time = (time.time() - start_time) * 1000
                await self.log_usage(
                    user.id, "/ai/analyze", request.analysis_type,
                    response_time, result.success, db
                )

                return result

            else:
                # Mock response for development (fallback models)
                return AITradingResponse(
                    success=True,
                    insights=[AIInsight(
                        type="analysis",
                        confidence=0.8,
                        symbol=request.symbol or "BTC",
                        message=f"Mock analysis for {user.email} (tier: {user.subscription_tier})",
                        data={"mock": True, "user_tier": user.subscription_tier},
                        timestamp=datetime.now().isoformat()
                    )],
                    analysis_time_ms=100
                )

        except Exception as e:
            # Log failed usage
            response_time = (time.time() - start_time) * 1000
            await self.log_usage(
                user.id, "/ai/analyze", request.analysis_type,
                response_time, False, db
            )
            raise e

# Global service instance
supernova_service = SuperNovaWebService()

# Enhanced FastAPI App
app = FastAPI(
    title="SuperNova AI Web Platform",
    description="Bloomberg Terminal Killer - Web Edition",
    version="1.0.0"
)

# CORS middleware
_CORS_ORIGINS = (
    ["*"] if settings.cors_allow_origins.strip() == "*"
    else [o.strip() for o in settings.cors_allow_origins.split(",") if o.strip()]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lifespan events
@app.on_event("startup")
async def _on_startup():
    logging.getLogger("supernova_web").info("SuperNova backend startup: initializing services")
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        logging.getLogger("supernova_web").error(f"DB init failed: {e}")

@app.on_event("shutdown")
async def _on_shutdown():
    logging.getLogger("supernova_web").info("SuperNova backend shutdown: cleaning up")
    try:
        if engine:
            engine.dispose()
    except Exception:
        pass
    try:
        if redis_client is not None:
            redis_client.close()
    except Exception:
        pass

# Dependency injection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(HTTPBearer()),
                          db: Session = Depends(get_db)) -> User:
    return await supernova_service.get_current_user(credentials, db)

# Authentication endpoints
@app.post("/auth/register", response_model=UserResponse)
async def register_user(user_data: UserRegistration, db: Session = Depends(get_db)):
    """Register new user"""
    # Check if user exists
    existing_user = db.query(User).filter(
        (User.email == user_data.email) | (User.username == user_data.username)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    # Create new user
    hashed_password = supernova_service.hash_password(user_data.password)
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        subscription_tier=SubscriptionTier.FREE,
        queries_reset_date=datetime.utcnow() + timedelta(days=30)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    # Calculate queries remaining
    limits = TIER_LIMITS[user.subscription_tier]
    queries_remaining = limits["monthly_queries"] - user.monthly_queries_used if limits["monthly_queries"] != -1 else -1

    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        subscription_tier=user.subscription_tier,
        monthly_queries_used=user.monthly_queries_used,
        queries_remaining=queries_remaining,
        created_at=user.created_at
    )

@app.post("/auth/login")
async def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    """User login"""
    user = db.query(User).filter(User.email == credentials.email).first()

    if not user or not supernova_service.verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account deactivated")

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    # Create JWT token
    token = supernova_service.create_jwt_token(user.id, user.email)

    # Calculate queries remaining
    limits = TIER_LIMITS[user.subscription_tier]
    queries_remaining = limits["monthly_queries"] - user.monthly_queries_used if limits["monthly_queries"] != -1 else -1

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            subscription_tier=user.subscription_tier,
            monthly_queries_used=user.monthly_queries_used,
            queries_remaining=queries_remaining,
            created_at=user.created_at
        )
    }

# Subscription management
@app.post("/subscription/upgrade")
async def upgrade_subscription(
    upgrade_data: SubscriptionUpgrade,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upgrade user subscription"""
    if upgrade_data.tier == SubscriptionTier.FREE:
        raise HTTPException(status_code=400, detail="Cannot upgrade to free tier")

    # Create Stripe subscription
    subscription_id = await supernova_service.create_stripe_subscription(
        current_user, upgrade_data.tier, upgrade_data.payment_method_id
    )

    # Update user subscription
    current_user.subscription_tier = upgrade_data.tier
    current_user.subscription_id = subscription_id
    current_user.monthly_queries_used = 0  # Reset usage on upgrade
    current_user.queries_reset_date = datetime.utcnow() + timedelta(days=30)

    db.commit()

    return {"message": f"Successfully upgraded to {upgrade_data.tier}", "subscription_id": subscription_id}

@app.get("/subscription/status")
async def get_subscription_status(current_user: User = Depends(get_current_user)):
    """Get current subscription status"""
    limits = TIER_LIMITS[current_user.subscription_tier]
    queries_remaining = limits["monthly_queries"] - current_user.monthly_queries_used if limits["monthly_queries"] != -1 else -1

    return {
        "subscription_tier": current_user.subscription_tier,
        "monthly_queries_used": current_user.monthly_queries_used,
        "queries_remaining": queries_remaining,
        "features": limits,
        "next_reset": current_user.queries_reset_date
    }

# Enhanced AI endpoints (using your existing service!)
@app.post("/ai/analyze", response_model=AITradingResponse)
async def enhanced_ai_analysis(
    request: EnhancedAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enhanced AI analysis with user context"""
    return await supernova_service.enhanced_ai_analysis(request, current_user, db)

@app.get("/ai/status")
async def get_ai_status(current_user: User = Depends(get_current_user)):
    """Get AI system status for current user"""
    if supernova_service.ai_service and ORIGINAL_AI_AVAILABLE:
        # Use your existing status endpoint
        status = await supernova_service.ai_service.get_system_status()
        return {
            "ai_engine": status.ai_engine,
            "agents_active": status.agents_active,
            "user_tier": current_user.subscription_tier,
            "performance_score": status.performance_score,
            "available_features": TIER_LIMITS[current_user.subscription_tier]
        }
    else:
        return {
            "ai_engine": "mock",
            "agents_active": 7,
            "user_tier": current_user.subscription_tier,
            "performance_score": 0.85,
            "available_features": TIER_LIMITS[current_user.subscription_tier]
        }

# Legacy compatibility (for your desktop app)
@app.post("/predict")
async def predict_compat(data: dict, api_key: str = None):
    """Legacy compatibility endpoint for desktop app"""
    # Desktop app can use API key or special header
    if api_key == os.getenv("DESKTOP_API_KEY", settings.desktop_api_key):
        # Allow desktop app full access
        if supernova_service.ai_service and ORIGINAL_AI_AVAILABLE:
            query = data.get("query") or data.get("text") or data.get("message", "")
            request = AIAnalysisRequest(
                query=query,
                portfolio_value=data.get("portfolio_value", 10000)
            )
            result = await supernova_service.ai_service.analyze_market_comprehensive(request)
            return {
                "success": result.success,
                "recommendation": result.recommendation,
                "error": result.error,
                "analysis_time_ms": result.analysis_time_ms
            }
        else:
            return {"success": False, "error": "AI service not available"}
    else:
        raise HTTPException(status_code=401, detail="Invalid API key")

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "SuperNova AI Web Platform",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "original_ai_available": ORIGINAL_AI_AVAILABLE
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))

    print("🌟 Starting SuperNova AI Web Platform...")
    print(f"🔗 Web API: http://localhost:{port}")
    print(f"📖 Documentation: http://localhost:{port}/docs")
    print(f"🚀 Original AI Available: {ORIGINAL_AI_AVAILABLE}")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
        reload=False
    )
