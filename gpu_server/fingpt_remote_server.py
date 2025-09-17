"""
FinGPT Remote GPU Server
========================

Host FinGPT on a dedicated GPU server (local or cloud) to offload processing
from your main development machine. This server exposes FinGPT via REST API.

Deployment Options:
- Local GPU server (RTX 4090, etc.)
- Cloud GPU (RunPod, Vast.ai, AWS/GCP/Azure)
- Dedicated server providers

Usage:
1. Deploy this script on your GPU server
2. Update SuperNova Bridge to point to remote FinGPT
3. Enjoy powerful FinGPT without local resource usage
"""

import os
import sys
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import asyncio
from contextlib import asynccontextmanager

# FastAPI for serving the API
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Add parent directory for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FinGPTServer")

# Global FinGPT instance
fingpt_core = None

class FinGPTRequest(BaseModel):
    """Request model for FinGPT analysis"""
    query: str
    portfolio_value: float = 10000
    user_context: Optional[Dict[str, Any]] = None

class FinGPTResponse(BaseModel):
    """Response model for FinGPT analysis"""
    success: bool
    recommendation: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time_ms: int = 0
    server_info: Dict[str, Any] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize FinGPT on server startup"""
    global fingpt_core
    
    logger.info("🚀 Starting FinGPT Remote GPU Server...")
    
    try:
        # Import FinGPT components
        from supernova.SuperNovaAdvisor import SuperNovaAdvisor
        
        # Initialize FinGPT core
        fingpt_core = SuperNovaAdvisor()
        logger.info("✅ FinGPT Core initialized successfully")
        
        # Log GPU information
        try:
            import torch
            if torch.cuda.is_available():
                gpu_count = torch.cuda.device_count()
                gpu_name = torch.cuda.get_device_name(0) if gpu_count > 0 else "Unknown"
                gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3 if gpu_count > 0 else 0
                logger.info(f"🎮 GPU Available: {gpu_name} ({gpu_memory:.1f}GB)")
                logger.info(f"🔢 GPU Count: {gpu_count}")
            else:
                logger.warning("⚠️ No GPU detected, using CPU")
        except ImportError:
            logger.warning("⚠️ PyTorch not available, cannot detect GPU")
            
        yield
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize FinGPT: {e}")
        fingpt_core = None
        yield
    finally:
        logger.info("🛑 Shutting down FinGPT Server...")

# Create FastAPI app with lifespan events
app = FastAPI(
    title="FinGPT Remote GPU Server",
    description="Dedicated GPU server for FinGPT financial analysis",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Server status endpoint"""
    return {
        "service": "FinGPT Remote GPU Server",
        "status": "operational",
        "version": "1.0.0",
        "fingpt_available": fingpt_core is not None
    }

@app.get("/status")
async def get_status():
    """Get detailed server status"""
    
    gpu_info = {}
    try:
        import torch
        if torch.cuda.is_available():
            gpu_info = {
                "gpu_available": True,
                "gpu_count": torch.cuda.device_count(),
                "gpu_name": torch.cuda.get_device_name(0),
                "gpu_memory_gb": torch.cuda.get_device_properties(0).total_memory / 1024**3,
                "gpu_memory_allocated_gb": torch.cuda.memory_allocated(0) / 1024**3,
                "gpu_memory_reserved_gb": torch.cuda.memory_reserved(0) / 1024**3
            }
        else:
            gpu_info = {"gpu_available": False, "device": "CPU"}
    except ImportError:
        gpu_info = {"gpu_available": "unknown", "pytorch_installed": False}
    
    return {
        "service": "FinGPT Remote GPU Server",
        "status": "operational" if fingpt_core else "fingpt_unavailable",
        "fingpt_core_status": "active" if fingpt_core else "inactive",
        "server_time": datetime.now().isoformat(),
        "gpu_info": gpu_info,
        "memory_usage": get_memory_usage(),
        "uptime_seconds": time.time() - start_time if 'start_time' in globals() else 0
    }

@app.post("/analyze", response_model=FinGPTResponse)
async def analyze_financial_query(request: FinGPTRequest):
    """Analyze financial query using FinGPT"""
    
    if not fingpt_core:
        raise HTTPException(
            status_code=503,
            detail="FinGPT core not available. Check server logs."
        )
    
    start_time = time.time()
    
    try:
        logger.info(f"🔍 Processing query: {request.query[:50]}...")
        
        # Call FinGPT analysis
        recommendation = await fingpt_core.analyze_request(
            request.query, 
            request.portfolio_value
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # Convert recommendation to dictionary
        rec_dict = {
            "action": recommendation.action,
            "confidence": recommendation.confidence,
            "symbol": recommendation.symbol,
            "asset_class": recommendation.asset_class.value if hasattr(recommendation.asset_class, 'value') else str(recommendation.asset_class),
            "entry_price": recommendation.entry_price,
            "target_price": recommendation.target_price,
            "stop_loss": recommendation.stop_loss,
            "position_size_percent": recommendation.position_size_percent,
            "probability_of_success": recommendation.probability_of_success,
            "expected_return": recommendation.expected_return,
            "max_drawdown_risk": recommendation.max_drawdown_risk,
            "holding_period": recommendation.holding_period,
            "rationale": recommendation.rationale,
            "key_factors": recommendation.key_factors,
            "risk_warnings": recommendation.risk_warnings,
            "market_context": recommendation.market_context,
            "timestamp": recommendation.timestamp.isoformat(),
            "analysis_duration_ms": recommendation.analysis_duration_ms
        }
        
        logger.info(f"✅ Analysis completed in {processing_time}ms")
        
        return FinGPTResponse(
            success=True,
            recommendation=rec_dict,
            processing_time_ms=processing_time,
            server_info={
                "server": "remote_gpu",
                "model": "FinGPT",
                "gpu_accelerated": is_gpu_available()
            }
        )
        
    except Exception as e:
        processing_time = int((time.time() - start_time) * 1000)
        logger.error(f"❌ Analysis failed: {e}")
        
        return FinGPTResponse(
            success=False,
            error=f"FinGPT analysis failed: {str(e)}",
            processing_time_ms=processing_time,
            server_info={
                "server": "remote_gpu",
                "error_occurred": True
            }
        )

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    
    if not fingpt_core:
        raise HTTPException(status_code=503, detail="FinGPT not available")
    
    # Quick test analysis
    try:
        start_time = time.time()
        test_result = await fingpt_core.analyze_request("Quick health check", 1000)
        response_time = int((time.time() - start_time) * 1000)
        
        return {
            "status": "healthy",
            "fingpt_responsive": True,
            "test_response_time_ms": response_time,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=503, 
            detail=f"FinGPT health check failed: {str(e)}"
        )

def get_memory_usage():
    """Get current memory usage"""
    try:
        import psutil
        process = psutil.Process()
        memory_info = process.memory_info()
        return {
            "rss_mb": memory_info.rss / 1024 / 1024,
            "vms_mb": memory_info.vms / 1024 / 1024,
            "cpu_percent": process.cpu_percent()
        }
    except ImportError:
        return {"psutil_not_available": True}

def is_gpu_available():
    """Check if GPU is available"""
    try:
        import torch
        return torch.cuda.is_available()
    except ImportError:
        return False

# Server startup
start_time = time.time()

def run_server(host: str = "0.0.0.0", port: int = 8003, workers: int = 1):
    """Run the FinGPT server"""
    
    logger.info(f"🚀 Starting FinGPT Remote GPU Server on {host}:{port}")
    logger.info(f"📡 API Documentation: http://{host}:{port}/docs")
    logger.info(f"🔍 Health Check: http://{host}:{port}/health")
    logger.info(f"📊 Status: http://{host}:{port}/status")
    
    uvicorn.run(
        "fingpt_remote_server:app",
        host=host,
        port=port,
        workers=workers,
        log_level="info",
        access_log=True
    )

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="FinGPT Remote GPU Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8003, help="Port to bind to")
    parser.add_argument("--workers", type=int, default=1, help="Number of worker processes")
    
    args = parser.parse_args()
    
    run_server(host=args.host, port=args.port, workers=args.workers)
