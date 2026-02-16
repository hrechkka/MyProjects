#!/bin/bash

# Script to run the Pediatric Dosage Calculator

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed. Please install Python 3."
    exit 1
fi

# Try to install dependencies if not available
echo "Checking dependencies..."
python3 -c "import pandas, matplotlib, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    python3 -m pip install --break-system-packages pandas matplotlib numpy 2>/dev/null || \
    python3 -m pip install --user pandas matplotlib numpy 2>/dev/null || \
    pip3 install pandas matplotlib numpy 2>/dev/null
fi

# Run the main program
echo "Starting Pediatric Dosage Calculator..."
python3 main.py

