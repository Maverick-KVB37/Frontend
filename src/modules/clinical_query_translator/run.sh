#!/bin/bash

echo "==============================================="
echo "  Starting Clinical Query Translator..."
echo "==============================================="

# 1. Start MongoDB Start
echo "\n[1/3] Checking MongoDB status..."
if systemctl is-active --quiet mongod; then
    echo "MongoDB is already running."
else
    echo "Starting MongoDB (may prompt for sudo password)..."
    sudo systemctl start mongod
    if [ $? -eq 0 ]; then
        echo " MongoDB started successfully."
    else
        echo " Failed to start MongoDB. Please check your installation."
        exit 1
    fi
fi

# 2. Setup Python Environment
echo "\n[2/3] Setting up Python Virtual Environment..."
if [ ! -d "venv" ]; then
    echo "Creating new virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing required dependencies..."
pip install -r backend/requirements.txt streamlit requests pandas plotly --quiet
echo "Dependencies loaded."

# 3. Launch Streamlit
echo "\n[3/3] Launching Streamlit User Interface..."
cd frontend
streamlit run streamlit_app.py
