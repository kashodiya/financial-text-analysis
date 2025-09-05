
# Financial Text Analysis System

A proof-of-concept system for analyzing financial texts using local Large Language Models (LLMs) without requiring ML training. This system is based on the findings from the Kansas City Fed research paper "Evaluating Local Language Models: An Application to Financial Earnings Calls."

## Overview

This system provides tools for analyzing financial texts such as earnings calls, FOMC statements, and financial news articles. It extracts insights on:

- **Sentiment**: Positive, neutral, or negative tone
- **Clarity**: How clear or ambiguous the language is
- **Temporality**: Past, present, or future orientation
- **Topics**: Key topics discussed in the text

## Architecture

The system consists of the following components:

1. **Document Processor**: Handles text extraction, segmentation, and speaker attribution
2. **LLM Interface**: Provides a unified interface to LLMs through LiteLLM
3. **Financial Analyzer**: Performs various types of financial text analysis
4. **Result Formatter**: Formats and exports analysis results

## Getting Started

### Prerequisites

- Python 3.8+
- Required Python packages (install with `pip install -r requirements.txt`)
- Access to LLMs through LiteLLM (configured via environment variables)

### Installation

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set up environment variables for LLM access (optional):
   ```
   export LLM_MODEL="anthropic.claude-3-sonnet-20240229"  # or your preferred model
   export ANTHROPIC_API_KEY="your_api_key"  # if using Anthropic models
   ```

### Usage

#### Web Interface

Run the web application:

```
python run_analysis.py --web
```

Then open your browser to http://localhost:56215 or http://ec2-34-200-177-101.compute-1.amazonaws.com:56215

#### Command Line

Analyze a specific file:

```
python run_analysis.py --file path/to/your/file.txt
```

Analyze sample files:

```
python run_analysis.py
```

Specify analysis types:

```
python run_analysis.py --file path/to/your/file.txt --analysis sentiment clarity
```

### Sample Files

The system comes with sample financial texts in the `data/sample_texts` directory:

- `earnings_call_sample.txt`: A sample earnings call transcript
- `fomc_statement_sample.txt`: A sample FOMC statement
- `financial_news_sample.txt`: A sample financial news article

## Output

Analysis results are saved to the `output` directory:

- JSON and CSV files with detailed analysis results
- Charts visualizing sentiment, clarity, temporality, and topics
- Executive report summarizing key findings

## Prompt Engineering

The system uses various prompt engineering techniques:

1. **Few-Shot Prompting**: Provides examples to guide the model
2. **Chain-of-Thought Prompting**: Encourages step-by-step reasoning
3. **Zero-Shot Prompting**: Direct queries for simpler tasks

## Limitations

- This is a proof-of-concept system and may not be suitable for production use
- Analysis quality depends on the capabilities of the underlying LLM
- The system does not handle very large documents efficiently

## License

This project is licensed under the MIT License - see the LICENSE file for details.
