#!/bin/bash

# Activity Monitor Analytics - Quick Setup Script
# Run this on your Raspberry Pi

echo "============================================================"
echo "  Activity Monitor Analytics Setup"
echo "============================================================"
echo ""

# Check if we're in the right directory
if [ ! -f "server_with_analytics.py" ]; then
    echo "❌ Error: server_with_analytics.py not found"
    echo "Please run this script from the directory containing the server files"
    exit 1
fi

echo "📦 Installing dependencies..."
pip install Flask flask-cors SQLAlchemy requests --break-system-packages

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install dependencies"
    exit 1
fi

echo ""
echo "📁 Creating templates directory..."
mkdir -p templates

if [ ! -f "templates/dashboard.html" ]; then
    echo "⚠️  Warning: templates/dashboard.html not found"
    echo "Please make sure to copy dashboard.html to the templates/ folder"
fi

echo ""
echo "🗄️  Initializing database..."
python3 << END
from database import init_db
init_db()
print("✅ Database initialized successfully")
END

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to initialize database"
    exit 1
fi

echo ""
echo "============================================================"
echo "  ✅ Setup Complete!"
echo "============================================================"
echo ""
echo "To start the server, run:"
echo "  python server_with_analytics.py"
echo ""
echo "Then open your browser to:"
echo "  http://localhost:5555"
echo ""
echo "Or from another computer:"
echo "  http://$(hostname -I | awk '{print $1}'):5555"
echo ""
echo "============================================================"
