#!/bin/bash
# Lucidity Setup Script
echo "========================================="
echo "  LUCIDITY - Portfolio Intelligence Platform"
echo "  Setup Script"
echo "========================================="
echo ""

# Check Python version
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python 3 not found. Please install Python 3.9+"
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate and install
echo "Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "========================================="
echo "  Setup Complete!"
echo "  Run: source venv/bin/activate"
echo "  Then: streamlit run app.py"
echo "========================================="
