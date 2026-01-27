"""
Pyr-Edge API Service

FastAPI backend providing REST endpoints for flow data access,
statistics, AI-powered analysis, and real-time updates.
"""

import logging
import os
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import bigquery
from pydantic import BaseModel, Field
from pythonjsonlogger import jsonlogger

from routers import flows, stats, ai_query, anomalies
from services.websocket_manager import WebSocketManager

# Configure logging
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger = logging.getLogger(__name__)
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    logger.info("Starting Pyr-Edge API service")

    # Initialize BigQuery client
    app.state.bq_client = bigquery.Client(project=os.getenv("GCP_PROJECT_ID"))

    # Initialize WebSocket manager
    app.state.ws_manager = WebSocketManager()

    yield

    # Cleanup
    logger.info("Shutting down Pyr-Edge API service")
    app.state.bq_client.close()


# Create FastAPI app
app = FastAPI(
    title="Pyr-Edge API",
    description="Network flow analysis API with AI-powered insights",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "pyr-edge-api",
        "version": "1.0.0"
    }


# Include routers
app.include_router(flows.router, prefix="/api/v1/flows", tags=["flows"])
app.include_router(stats.router, prefix="/api/v1/stats", tags=["statistics"])
app.include_router(ai_query.router, prefix="/api/v1/ai", tags=["ai"])
app.include_router(anomalies.router, prefix="/api/v1/anomalies", tags=["anomalies"])


# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time flow updates"""
    await app.state.ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and receive any client messages
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
    except WebSocketDisconnect:
        app.state.ws_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
