"""
Module entry point for running the service with: python -m src
This allows the Dockerfile CMD to work correctly.
"""

import uvicorn

from .main import app

if __name__ == "__main__":
    # Run the FastAPI application on port 9090
    # This matches the containerPort in helm/templates/deployment.yaml
    uvicorn.run(app, host="0.0.0.0", port=9090, log_level="info")
