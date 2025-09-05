

#!/usr/bin/env python3

"""
Test script for Financial Text Analysis System

This script tests the system by analyzing the sample files and printing the results.
"""

import os
import json
from src.preprocessing.document_processor import DocumentProcessor, segment_by_token_limit
from src.models.llm_interface import LLMInterface
from src.analysis.financial_analyzer import FinancialAnalyzer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_document_processor():
    """Test the document processor"""
    print("\n=== Testing Document Processor ===")
    
    processor = DocumentProcessor()
    
    # Get sample files
    sample_dir = os.path.join(os.getcwd(), "data", "sample_texts")
    sample_files = [os.path.join(sample_dir, f) for f in os.listdir(sample_dir) 
                   if os.path.isfile(os.path.join(sample_dir, f))]
    
    for file_path in sample_files:
        print(f"\nProcessing: {os.path.basename(file_path)}")
        segments = processor.process_file(file_path)
        print(f"Found {len(segments)} segments")
        
        # Print first segment details
        if segments:
            first_segment = segments[0]
            print(f"First segment:")
            print(f"  ID: {first_segment.segment_id}")
            print(f"  Speaker: {first_segment.speaker}")
            print(f"  Role: {first_segment.role}")
            print(f"  Type: {first_segment.segment_type}")
            print(f"  Text preview: {first_segment.text[:100]}...")


def test_llm_interface():
    """Test the LLM interface"""
    print("\n=== Testing LLM Interface ===")
    
    # Create LLM interface
    llm = LLMInterface()
    
    # Test simple prompt
    print("\nTesting simple prompt...")
    response = llm.generate_response(
        prompt="What is the capital of France?",
        temperature=0.1,
        max_tokens=50
    )
    print(f"Response: {response}")
    
    # Test sentiment analysis template
    print("\nTesting sentiment analysis template...")
    text = "Our Q2 results exceeded expectations with revenue growth of 15% year-over-year."
    result = llm.analyze_with_prompt_template(text, "sentiment_zero_shot")
    print(f"Result: {result}")


def test_financial_analyzer():
    """Test the financial analyzer"""
    print("\n=== Testing Financial Analyzer ===")
    
    # Create components
    llm = LLMInterface()
    analyzer = FinancialAnalyzer(llm)
    
    # Test text
    text = """
    We're pleased to report strong financial results for the quarter. 
    Revenue increased by 12% compared to the same period last year, 
    and our operating margin expanded to 18.5%. Looking ahead, we expect 
    continued growth in the second half of the year.
    """
    
    # Test sentiment analysis
    print("\nTesting sentiment analysis...")
    sentiment = analyzer.analyze_sentiment(text)
    print(f"Sentiment: {json.dumps(sentiment, indent=2)}")
    
    # Test clarity analysis
    print("\nTesting clarity analysis...")
    clarity = analyzer.analyze_clarity(text)
    print(f"Clarity: {json.dumps(clarity, indent=2)}")
    
    # Test temporality analysis
    print("\nTesting temporality analysis...")
    temporality = analyzer.analyze_temporality(text)
    print(f"Temporality: {json.dumps(temporality, indent=2)}")
    
    # Test topic extraction
    print("\nTesting topic extraction...")
    topics = analyzer.extract_topics(text)
    print(f"Topics: {json.dumps(topics, indent=2)}")


def main():
    """Main function"""
    print("=== Financial Text Analysis System Test ===")
    
    # Test document processor
    test_document_processor()
    
    # Test LLM interface if API keys are configured
    if os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("AWS_ACCESS_KEY_ID"):
        test_llm_interface()
        test_financial_analyzer()
    else:
        print("\nSkipping LLM tests as no API keys are configured.")
        print("To run LLM tests, set the appropriate environment variables.")


if __name__ == "__main__":
    main()

