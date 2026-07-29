"""
Main FastAPI application entry point.
This is a simple Hello World service for Kubernetes deployment.
"""

import os
from datetime import datetime

from fastapi import FastAPI

# Create FastAPI application instance
app = FastAPI(
    title="Hello World Service",
    description="A simple Python microservice template for CIQ SaaS",
    version="1.0.0",
)


@app.get("/")
async def root():
    """
    Root endpoint returning a hello world message.
    """
    return {
        "message": "Hello World from CIQ SaaS Service!",
        "service": "service-p1",
        "timestamp": datetime.utcnow().isoformat(),
        "status": "healthy",
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for Kubernetes liveness/readiness probes.
    """
    return {
        "status": "healthy",
        "service": "service-p1",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/info")
async def info():
    """
    Service information endpoint.
    """
    return {
        "service_name": "service-p1",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "python_version": os.sys.version,
    }


if __name__ == "__main__":
    import uvicorn

    # Run the application on port 9090 (matches the container port in deployment.yaml)
    uvicorn.run(app, host="0.0.0.0", port=9090)
