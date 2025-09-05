

#!/bin/bash

# Script to run the Financial Text Analysis System web application

echo "Starting Financial Text Analysis System web application..."

# Create necessary directories if they don't exist
mkdir -p output
mkdir -p uploads
mkdir -p templates

# Check if templates/index.html exists, if not run init.sh
if [ ! -f templates/index.html ]; then
  echo "Running initialization script..."
  ./init.sh
fi

# Run the web application
python run_analysis.py --web --port 56215 --host 0.0.0.0

