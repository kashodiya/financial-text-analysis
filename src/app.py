

"""
Main Application for Financial Text Analysis System

This module provides the main entry point for the Financial Text Analysis System,
integrating all components and providing a web interface.
"""

import os
import json
import argparse
from typing import Dict, List, Any, Optional, Union
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

from src.preprocessing.document_processor import DocumentProcessor, segment_by_token_limit
from src.models.llm_interface import LLMInterface
from src.analysis.financial_analyzer import FinancialAnalyzer, AnalysisAggregator
from src.output.result_formatter import ResultFormatter


# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize components
document_processor = DocumentProcessor()
llm_interface = LLMInterface()
financial_analyzer = FinancialAnalyzer(llm_interface)
result_formatter = ResultFormatter()


@app.route('/')
def index():
    """Render the main page"""
    return """
    <html>
    <head>
        <title>Financial Text Analysis System</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
            h1 { color: #2c3e50; }
            h2 { color: #3498db; margin-top: 30px; }
            .container { max-width: 800px; margin: 0 auto; }
            .form-group { margin-bottom: 20px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            textarea { width: 100%; height: 200px; padding: 10px; }
            select { padding: 8px; width: 100%; }
            button { background-color: #3498db; color: white; padding: 10px 15px; border: none; cursor: pointer; }
            button:hover { background-color: #2980b9; }
            .result { margin-top: 30px; padding: 20px; background-color: #f8f9fa; border-radius: 5px; }
            .loading { display: none; margin-top: 20px; }
            .error { color: red; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Financial Text Analysis System</h1>
            <p>This system analyzes financial texts using local LLMs to extract insights on sentiment, clarity, temporality, and topics.</p>
            
            <div class="form-group">
                <label for="analysis-type">Analysis Type:</label>
                <select id="analysis-type">
                    <option value="sentiment">Sentiment Analysis</option>
                    <option value="clarity">Clarity Assessment</option>
                    <option value="temporality">Temporality Analysis</option>
                    <option value="topics">Topic Extraction</option>
                    <option value="comprehensive">Comprehensive Analysis</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="text-input">Enter Financial Text:</label>
                <textarea id="text-input" placeholder="Paste financial text here..."></textarea>
            </div>
            
            <button id="analyze-btn">Analyze Text</button>
            
            <div id="loading" class="loading">Analyzing... This may take a few moments.</div>
            
            <div id="result" class="result" style="display:none;">
                <h2>Analysis Results</h2>
                <pre id="result-content"></pre>
            </div>
        </div>
        
        <script>
            document.getElementById('analyze-btn').addEventListener('click', async () => {
                const text = document.getElementById('text-input').value;
                const analysisType = document.getElementById('analysis-type').value;
                
                if (!text) {
                    alert('Please enter some text to analyze.');
                    return;
                }
                
                // Show loading indicator
                document.getElementById('loading').style.display = 'block';
                document.getElementById('result').style.display = 'none';
                
                try {
                    const response = await fetch('/api/analyze', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ text, analysis_type: analysisType }),
                    });
                    
                    const data = await response.json();
                    
                    // Display result
                    document.getElementById('result-content').textContent = JSON.stringify(data, null, 2);
                    document.getElementById('result').style.display = 'block';
                } catch (error) {
                    document.getElementById('result-content').textContent = `Error: ${error.message}`;
                    document.getElementById('result').style.display = 'block';
                    document.getElementById('result-content').classList.add('error');
                } finally {
                    document.getElementById('loading').style.display = 'none';
                }
            });
        </script>
    </body>
    </html>
    """


@app.route('/api/analyze', methods=['POST'])
def analyze_text():
    """API endpoint for analyzing text"""
    data = request.json
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400
    
    text = data['text']
    analysis_type = data.get('analysis_type', 'sentiment')
    
    try:
        # Perform analysis based on type
        if analysis_type == 'sentiment':
            result = financial_analyzer.analyze_sentiment(text)
        elif analysis_type == 'clarity':
            result = financial_analyzer.analyze_clarity(text)
        elif analysis_type == 'temporality':
            result = financial_analyzer.analyze_temporality(text)
        elif analysis_type == 'topics':
            result = financial_analyzer.extract_topics(text)
        elif analysis_type == 'comprehensive':
            result = financial_analyzer.comprehensive_analysis(text)
        else:
            return jsonify({'error': 'Invalid analysis type'}), 400
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze_file', methods=['POST'])
def analyze_file():
    """API endpoint for analyzing a file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save the uploaded file
    upload_dir = os.path.join(os.getcwd(), 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)
    file.save(file_path)
    
    try:
        # Process the document
        segments = document_processor.process_file(file_path)
        
        # Respect token limits
        segments = segment_by_token_limit(segments)
        
        # Analyze segments
        analysis_types = request.form.getlist('analysis_types')
        if not analysis_types:
            analysis_types = ['sentiment', 'clarity', 'temporality', 'topics']
        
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
        base_filename = os.path.splitext(file.filename)[0]
        json_path = result_formatter.save_json(results, f"{base_filename}_results")
        csv_path = result_formatter.save_csv(results, f"{base_filename}_results")
        
        # Generate charts if requested
        charts = {}
        if request.form.get('generate_charts', 'false').lower() == 'true':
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
        
        # Generate report if requested
        report = None
        if request.form.get('generate_report', 'false').lower() == 'true':
            report = result_formatter.generate_executive_report(
                aggregated, f"{base_filename}_report")
        
        return jsonify({
            'segments_analyzed': len(results),
            'aggregated_results': aggregated,
            'result_files': {
                'json': os.path.basename(json_path),
                'csv': os.path.basename(csv_path),
                'charts': {k: os.path.basename(v) for k, v in charts.items()} if charts else {},
                'report': os.path.basename(report) if report else None
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        # Clean up the uploaded file
        if os.path.exists(file_path):
            os.remove(file_path)


@app.route('/output/<path:filename>')
def download_file(filename):
    """Download a result file"""
    return send_from_directory(result_formatter.output_dir, filename)


def process_file_cli(file_path, analysis_types=None, output_dir=None):
    """Process a file from the command line"""
    if output_dir:
        global result_formatter
        result_formatter = ResultFormatter(output_dir)
    
    # Process the document
    segments = document_processor.process_file(file_path)
    
    # Respect token limits
    segments = segment_by_token_limit(segments)
    
    # Set default analysis types if not provided
    if not analysis_types:
        analysis_types = ['sentiment', 'clarity', 'temporality', 'topics']
    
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
    
    print(f"Analysis complete. Results saved to {result_formatter.output_dir}")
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Financial Text Analysis System')
    parser.add_argument('--web', action='store_true', help='Start the web server')
    parser.add_argument('--file', type=str, help='Process a specific file')
    parser.add_argument('--output', type=str, help='Output directory for results')
    parser.add_argument('--analysis', type=str, nargs='+', 
                        choices=['sentiment', 'clarity', 'temporality', 'topics', 'comprehensive'],
                        help='Types of analysis to perform')
    parser.add_argument('--port', type=int, default=5000, help='Port for web server')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host for web server')
    
    args = parser.parse_args()
    
    if args.file:
        # Process a specific file
        process_file_cli(args.file, args.analysis, args.output)
    elif args.web:
        # Start the web server
        app.run(host=args.host, port=args.port, debug=True)
    else:
        # Default to web server
        app.run(host='0.0.0.0', port=56215, debug=True)

