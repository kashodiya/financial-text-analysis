
#!/usr/bin/env python3

"""
Run script for Financial Text Analysis System

This script provides a simple way to run the Financial Text Analysis System
either as a web application or to analyze specific files.
"""

import os
import sys
import argparse
from src.preprocessing.document_processor import DocumentProcessor, segment_by_token_limit
from src.analysis.financial_analyzer import FinancialAnalyzer, AnalysisAggregator
from src.output.result_formatter import ResultFormatter
from src.models.llm_interface import LLMInterface


def analyze_file(file_path, analysis_types=None, output_dir=None):
    """Analyze a specific file"""
    # Initialize components
    document_processor = DocumentProcessor()
    llm_interface = LLMInterface()
    financial_analyzer = FinancialAnalyzer(llm_interface)
    
    # Set output directory
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        result_formatter = ResultFormatter(output_dir)
    else:
        output_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(output_dir, exist_ok=True)
        result_formatter = ResultFormatter(output_dir)
    
    print(f"Processing file: {file_path}")
    
    # Process the document
    segments = document_processor.process_file(file_path)
    print(f"Found {len(segments)} segments")
    
    # Respect token limits
    segments = segment_by_token_limit(segments)
    print(f"After token limiting: {len(segments)} segments")
    
    # Set default analysis types if not provided
    if not analysis_types:
        analysis_types = ['sentiment', 'clarity', 'temporality', 'topics']
    
    print(f"Performing analysis: {', '.join(analysis_types)}")
    
    # Analyze segments
    results = financial_analyzer.batch_analyze_segments(segments, analysis_types)
    
    # Aggregate results
    aggregated = {}
    
    if 'sentiment' in analysis_types:
        aggregated['sentiment'] = AnalysisAggregator.aggregate_sentiment(results)
    
    if 'clarity' in analysis_types:
        aggregated['clarity'] = AnalysisAggregator.aggregate_clarity(results)
    
    if 'temporality' in analysis_types:
        aggregated['temporality'] = AnalysisAggregator.aggregate_temporality(results)
    
    if 'topics' in analysis_types:
        aggregated['topics'] = AnalysisAggregator.aggregate_topics(results)
    
    # Aggregate by speaker
    aggregated['speakers'] = AnalysisAggregator.aggregate_by_speaker(results)
    
    # Save results
    base_filename = os.path.splitext(os.path.basename(file_path))[0]
    json_path = result_formatter.save_json(results, f"{base_filename}_results")
    csv_path = result_formatter.save_csv(results, f"{base_filename}_results")
    
    # Generate charts
    charts = {}
    if 'sentiment' in aggregated:
        charts['sentiment'] = result_formatter.create_sentiment_chart(
            aggregated['sentiment'], f"{base_filename}_sentiment")
    
    if 'clarity' in aggregated:
        charts['clarity'] = result_formatter.create_clarity_chart(
            aggregated['clarity'], f"{base_filename}_clarity")
    
    if 'temporality' in aggregated:
        charts['temporality'] = result_formatter.create_temporality_chart(
            aggregated['temporality'], f"{base_filename}_temporality")
    
    if 'topics' in aggregated:
        charts['topics'] = result_formatter.create_topics_chart(
            aggregated['topics'], f"{base_filename}_topics")
    
    if 'speakers' in aggregated:
        charts['speakers'] = result_formatter.create_speaker_comparison_chart(
            aggregated['speakers'], f"{base_filename}_speakers")
    
    # Generate report
    report = result_formatter.generate_executive_report(
        aggregated, f"{base_filename}_report")
    
    print(f"\nAnalysis complete. Results saved to {result_formatter.output_dir}")
    print(f"JSON: {os.path.basename(json_path)}")
    print(f"CSV: {os.path.basename(csv_path)}")
    print(f"Charts: {', '.join(os.path.basename(v) for v in charts.values())}")
    print(f"Report: {os.path.basename(report)}")
    
    return {
        'segments_analyzed': len(results),
        'aggregated_results': aggregated,
        'result_files': {
            'json': json_path,
            'csv': csv_path,
            'charts': charts,
            'report': report
        }
    }


def run_web_app():
    """Run the web application"""
    from src.app import app
    app.run(host='0.0.0.0', port=56215, debug=True, threaded=True)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Financial Text Analysis System')
    parser.add_argument('--web', action='store_true', help='Start the web server')
    parser.add_argument('--file', type=str, help='Process a specific file')
    parser.add_argument('--output', type=str, help='Output directory for results')
    parser.add_argument('--analysis', type=str, nargs='+', 
                        choices=['sentiment', 'clarity', 'temporality', 'topics', 'comprehensive'],
                        help='Types of analysis to perform')
    
    args = parser.parse_args()
    
    if args.file:
        # Process a specific file
        analyze_file(args.file, args.analysis, args.output)
    elif args.web:
        # Start the web server
        run_web_app()
    else:
        # Default to analyzing sample files
        print("No file or web option specified. Analyzing sample files...")
        
        # Create output directory
        output_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        # Get sample files
        sample_dir = os.path.join(os.getcwd(), "data", "sample_texts")
        sample_files = [os.path.join(sample_dir, f) for f in os.listdir(sample_dir) if os.path.isfile(os.path.join(sample_dir, f))]
        
        if not sample_files:
            print("No sample files found. Please provide a file with --file or run the web app with --web")
            sys.exit(1)
        
        # Analyze each sample file
        for file_path in sample_files:
            print(f"\n{'='*50}")
            print(f"Analyzing {os.path.basename(file_path)}")
            print(f"{'='*50}\n")
            analyze_file(file_path, output_dir=output_dir)


if __name__ == "__main__":
    main()
