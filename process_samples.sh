


#!/bin/bash

# Script to process sample files with the Financial Text Analysis System

echo "Processing sample files with Financial Text Analysis System..."

# Create output directory if it doesn't exist
mkdir -p output

# Get list of sample files
SAMPLE_DIR="data/sample_texts"
SAMPLE_FILES=$(ls $SAMPLE_DIR)

# Process each sample file
for file in $SAMPLE_FILES; do
  echo "Processing $file..."
  python run_analysis.py --file "$SAMPLE_DIR/$file" --output output
  echo "Done processing $file."
  echo "----------------------------------------"
done

echo "All sample files processed. Results are in the output directory."


