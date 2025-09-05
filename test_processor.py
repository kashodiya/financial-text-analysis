


#!/usr/bin/env python3

"""
Test script for the Document Processor component

This script tests the document processor functionality without requiring LLM access.
"""

import os
import json
from src.preprocessing.document_processor import DocumentProcessor, segment_by_token_limit, DocumentSegment


def main():
    """Main function"""
    print("=== Document Processor Test ===")
    
    # Create document processor
    processor = DocumentProcessor()
    
    # Get sample files
    sample_dir = os.path.join(os.getcwd(), "data", "sample_texts")
    sample_files = [os.path.join(sample_dir, f) for f in os.listdir(sample_dir) 
                   if os.path.isfile(os.path.join(sample_dir, f))]
    
    # Process each sample file
    for file_path in sample_files:
        print(f"\n{'='*50}")
        print(f"Processing: {os.path.basename(file_path)}")
        print(f"{'='*50}")
        
        # Process the file
        segments = processor.process_file(file_path)
        print(f"Found {len(segments)} segments")
        
        # Apply token limiting
        limited_segments = segment_by_token_limit(segments)
        print(f"After token limiting: {len(limited_segments)} segments")
        
        # Print details of each segment
        for i, segment in enumerate(segments):
            print(f"\nSegment {i+1}:")
            print(f"  ID: {segment.segment_id}")
            print(f"  Speaker: {segment.speaker}")
            print(f"  Role: {segment.role}")
            print(f"  Type: {segment.segment_type}")
            print(f"  Text preview: {segment.text[:100]}...")
            
            # Print metadata
            if segment.metadata:
                print(f"  Metadata:")
                for key, value in segment.metadata.items():
                    print(f"    {key}: {value}")
        
        # Save segments to JSON for inspection
        output_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, f"{os.path.splitext(os.path.basename(file_path))[0]}_segments.json")
        
        # Convert segments to dictionaries
        segments_dict = []
        for segment in segments:
            segments_dict.append({
                "segment_id": segment.segment_id,
                "speaker": segment.speaker,
                "role": segment.role,
                "segment_type": segment.segment_type,
                "text": segment.text,
                "metadata": segment.metadata
            })
        
        # Save to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(segments_dict, f, indent=2)
        
        print(f"\nSegments saved to {output_file}")


if __name__ == "__main__":
    main()


