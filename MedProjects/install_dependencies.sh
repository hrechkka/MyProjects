#!/bin/bash

echo "Installing dependencies for Pediatric Dosage Calculator..."
echo ""

# Try different installation methods
if python3 -m pip install --break-system-packages pandas matplotlib numpy; then
    echo "✅ Dependencies installed successfully!"
elif python3 -m pip install --user pandas matplotlib numpy; then
    echo "✅ Dependencies installed successfully (user installation)!"
elif pip3 install pandas matplotlib numpy; then
    echo "✅ Dependencies installed successfully!"
else
    echo "❌ Installation failed. Please install manually:"
    echo "   python3 -m pip install --break-system-packages pandas matplotlib numpy"
    exit 1
fi

echo ""
echo "You can now run the program with: python3 main.py"

