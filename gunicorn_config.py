"""
Gunicorn Configuration for Azure Web App
Optimized for FastAPI with Uvicorn workers
"""
import multiprocessing
import os

# Server socket
# Azure sets PORT environment variable, default to 8000 for local
bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"
backlog = 2048

# Worker processes
# For Azure App Service, use 2-4 workers max due to memory constraints
# For local/better hardware: cpu_count * 2 + 1
workers = int(os.getenv('GUNICORN_WORKERS', '2'))  # Conservative for Azure
worker_class = 'uvicorn.workers.UvicornWorker'  # ASGI worker for FastAPI
worker_connections = 1000
max_requests = 1000  # Restart worker after this many requests (prevent memory leaks)
max_requests_jitter = 50  # Add randomness to prevent all workers restarting at once
timeout = 300  # 5 minutes for long-running requests (image generation)
graceful_timeout = 30  # Time to finish existing requests on shutdown
keepalive = 5

# Logging
accesslog = '-'  # Log to stdout
errorlog = '-'   # Log to stderr
loglevel = 'info'
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = 'voice2image'

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (if needed)
keyfile = None
certfile = None
