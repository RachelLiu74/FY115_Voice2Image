#!/bin/bash
# Build script for Azure deployment

set -e  # Exit on error

echo "=========================================="
echo "Building Voice2Image for Azure Deployment"
echo "=========================================="

# 1. Build Frontend
echo ""
echo "Step 1: Building React Frontend..."
cd frontend

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

# Build production version
echo "Building production bundle..."
npm run build

# Check if build succeeded
if [ ! -d "dist" ]; then
    echo "ERROR: Frontend build failed - dist directory not found"
    exit 1
fi

echo "✅ Frontend build complete"

# 2. Copy frontend build to backend static directory
echo ""
echo "Step 2: Copying frontend build to backend..."
cd ..
rm -rf static/frontend
mkdir -p static/frontend
cp -r frontend/dist/* static/frontend/

echo "✅ Frontend files copied to static/frontend"

# 3. Verify Python dependencies
echo ""
echo "Step 3: Verifying Python dependencies..."
if [ ! -f "requirements.txt" ]; then
    echo "ERROR: requirements.txt not found"
    exit 1
fi

echo "✅ requirements.txt found"

# 4. Make startup script executable
echo ""
echo "Step 4: Setting permissions..."
chmod +x startup.sh

echo "✅ Permissions set"

# 5. Create deployment summary
echo ""
echo "=========================================="
echo "✅ Build Complete - Ready for Azure Deployment"
echo "=========================================="
echo ""
echo "Files ready:"
echo "  - Frontend: static/frontend/"
echo "  - Backend: app.py, requirements.txt"
echo "  - Config: startup.sh, gunicorn_config.py"
echo ""
echo "Next steps:"
echo "  1. Commit and push to GitHub"
echo "  2. Deploy to Azure Web App Service"
echo "  3. Set environment variables in Azure Portal"
echo ""
