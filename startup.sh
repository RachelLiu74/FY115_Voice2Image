#!/bin/bash
# Azure Web App Startup Script

echo "Starting Voice2Image Application..."

# Install system dependencies if needed
# apt-get update && apt-get install -y ffmpeg

# Create necessary directories
mkdir -p static/generated
mkdir -p logs

# Set permissions
chmod 755 static/generated
chmod 755 logs

# Start the application with Gunicorn
echo "Starting Gunicorn server..."
gunicorn app:app \
    --config gunicorn_config.py \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --timeout 300 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log \
    --log-level info
