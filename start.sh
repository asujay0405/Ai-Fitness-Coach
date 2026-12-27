#!/bin/bash
set -e

cd "$HOME/Documents/Ai-Fitness-Coach"

source .venv/bin/activate

echo "Checking Python environment..."
python --version

echo "Checking essential packages..."
python -c "import streamlit, cv2, mediapipe, numpy, reportlab"

if [ ! -f .env ]; then
    echo "ERROR: .env file missing"
    exit 1
fi

echo "Checking application syntax..."
python -m py_compile main.py

echo "Starting Forever Fit..."
python -m streamlit run main.py
