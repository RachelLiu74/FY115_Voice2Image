#!/bin/bash
# Start script for Gunicorn with proper configuration

# Exit on error
set -e

# Activate conda environment if exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Set environment variables if not set
export PORT=${PORT:-8000}
export PYTHONUNBUFFERED=1

echo "==========================================="
echo "Starting Voice2Image API with Gunicorn"
echo "==========================================="
echo "Port: $PORT"
echo "Workers: ${GUNICORN_WORKERS:-2}"
echo "Python: $(python3 --version)"
echo "==========================================="

# Start Gunicorn with configuration file
exec gunicorn app:app \
    --config gunicorn_config.py \
    --log-level info \
    --access-logfile - \
    --error-logfile -
