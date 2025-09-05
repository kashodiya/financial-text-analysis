
"""
LLM Interface Module for Financial Text Analysis System

This module handles interactions with Large Language Models through LiteLLM,
which provides a unified interface to various LLM providers including Bedrock.
"""

import os
import json
from typing import Dict, List, Any, Optional, Union
import litellm
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()


class LLMInterface:
    """Interface for interacting with Large Language Models"""
    
    def __init__(self, model_name: str = None, api_key: str = None):
        """
        Initialize the LLM interface
        
        Args:
            model_name: The name of the model to use (default: from env var or "anthropic.claude-3-sonnet-20240229")
            api_key: API key for the model provider (default: from env var)
        """
        self.model_name = model_name or os.getenv("LLM_MODEL", "anthropic.claude-3-sonnet-20240229")
        
        # Set API key if provided, otherwise rely on environment variables
        if api_key:
            if "anthropic" in self.model_name.lower():
                os.environ["ANTHROPIC_API_KEY"] = api_key
            elif "bedrock" in self.model_name.lower():
                os.environ["AWS_ACCESS_KEY_ID"] = api_key.split(":")[0]
                os.environ["AWS_SECRET_ACCESS_KEY"] = api_key.split(":")[1]
            else:
                os.environ["OPENAI_API_KEY"] = api_key
    
    def generate_response(self, 
                         prompt: str, 
                         system_prompt: str = None,
                         temperature: float = 0.1,
                         max_tokens: int = 1000) -> str:
        """
        Generate a response from the LLM
        
        Args:
            prompt: The user prompt to send to the model
            system_prompt: Optional system prompt to set context
            temperature: Controls randomness (0.0-1.0)
            max_tokens: Maximum number of tokens to generate
            
        Returns:
            The generated text response
        """
        messages = []
        
        # Add system prompt if provided
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # Add user prompt
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = litellm.completion(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return f"Error: {str(e)}"
    
    def analyze_with_prompt_template(self, 
                                    text: str, 
                                    template_name: str,
                                    template_vars: Dict[str, Any] = None) -> Any:
        """
        Analyze text using a predefined prompt template
        
        Args:
            text: The text to analyze
            template_name: Name of the prompt template to use
            template_vars: Variables to substitute in the template
            
        Returns:
            The analysis result (could be text or structured data)
        """
        # Get the prompt template
        prompt_template = self._get_prompt_template(template_name)
        
        # Prepare template variables
        vars_dict = template_vars or {}
        vars_dict["TEXT"] = text
        
        # Format the prompt
        formatted_prompt = prompt_template["prompt"].format(**vars_dict)
        system_prompt = prompt_template.get("system_prompt")
        
        # Generate response
        response = self.generate_response(
            prompt=formatted_prompt,
            system_prompt=system_prompt,
            temperature=prompt_template.get("temperature", 0.1),
            max_tokens=prompt_template.get("max_tokens", 1000)
        )
        
        # Parse response if needed
        if prompt_template.get("output_format") == "json":
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # If JSON parsing fails, extract JSON from the response
                json_match = self._extract_json_from_text(response)
                if json_match:
                    return json.loads(json_match)
                return {"error": "Failed to parse JSON response", "raw_response": response}
        
        return response
    
    def _get_prompt_template(self, template_name: str) -> Dict[str, Any]:
        """Get a prompt template by name"""
        templates = {
            # Sentiment analysis templates
            "sentiment_zero_shot": {
                "prompt": "Analyze the sentiment of the following financial text. Classify it as positive, neutral, or negative. Provide a brief explanation for your classification.\n\nText: {TEXT}",
                "system_prompt": "You are a financial analyst expert specializing in sentiment analysis.",
                "temperature": 0.1,
                "max_tokens": 300
            },
            "sentiment_few_shot": {
                "prompt": """Analyze the sentiment of financial texts. Classify each as positive, neutral, or negative.

Example 1:
Text: "Our Q2 results exceeded expectations with revenue growth of 15% year-over-year. We're raising our full-year guidance based on strong performance across all business segments."
Analysis: Positive (Strong revenue growth, raising guidance)

Example 2:
Text: "While we saw modest growth in our core business, increased competition and supply chain challenges impacted our margins this quarter."
Analysis: Neutral (Growth offset by challenges)

Example 3:
Text: "We are disappointed with our Q3 performance. Revenue declined 8% year-over-year, and we expect continued headwinds in the coming quarters."
Analysis: Negative (Revenue decline, negative outlook)

Now analyze this text:
{TEXT}""",
                "temperature": 0.1,
                "max_tokens": 300
            },
            "sentiment_cot": {
                "prompt": """Analyze the sentiment of the following financial text. Think step by step about the language used, key financial metrics mentioned, and overall tone. Then classify it as positive, neutral, or negative.

Text: {TEXT}

Step 1: Identify key financial metrics and their direction (increasing/decreasing).
Step 2: Note the language tone (optimistic, cautious, disappointed, etc.).
Step 3: Consider forward-looking statements and guidance.
Step 4: Weigh positive and negative elements.
Step 5: Determine the overall sentiment classification.

Analysis:""",
                "temperature": 0.1,
                "max_tokens": 600
            },
            
            # Clarity assessment templates
            "clarity_analysis": {
                "prompt": """Assess the clarity of the following financial text. Consider factors such as:
- Use of jargon and technical terms
- Sentence complexity
- Ambiguity and vagueness
- Concrete vs. abstract language

Rate the clarity on a scale of 1-5 where:
1 = Very unclear (highly technical, complex, ambiguous)
3 = Moderately clear (balanced)
5 = Very clear (straightforward, concrete, precise)

Provide a brief explanation for your rating.

Text: {TEXT}""",
                "temperature": 0.1,
                "max_tokens": 400
            },
            
            # Temporality analysis templates
            "temporality_analysis": {
                "prompt": """Analyze the temporal orientation of the following financial text. Determine whether it primarily focuses on:
- Past events and performance
- Present situation and current conditions
- Future outlook and projections

Provide the dominant temporal orientation (past, present, or future) and explain your reasoning with specific examples from the text.

Text: {TEXT}""",
                "temperature": 0.1,
                "max_tokens": 400
            },
            
            # Topic modeling templates
            "topic_extraction": {
                "prompt": """Extract the top 5 specific financial topics discussed in the following text. For each topic:
1. Provide a concise label (1-3 words)
2. Include a brief explanation of why this is a key topic
3. Rate its importance in the text (high, medium, low)

Format your response as a JSON object with an array of topics.

Text: {TEXT}""",
                "system_prompt": "You are a financial topic modeling expert. Extract specific, meaningful topics from financial texts and return them in valid JSON format.",
                "temperature": 0.2,
                "max_tokens": 800,
                "output_format": "json"
            },
            
            # Comprehensive analysis template
            "comprehensive_analysis": {
                "prompt": """Perform a comprehensive analysis of the following financial text. Analyze:

1. SENTIMENT: Overall sentiment (positive, neutral, negative)
2. CLARITY: Clarity rating (1-5 scale)
3. TEMPORALITY: Primary temporal orientation (past, present, future)
4. TOPICS: Top 3 specific financial topics discussed
5. KEY_METRICS: Any specific financial metrics mentioned with their values
6. FORWARD_GUIDANCE: Any forward-looking statements or guidance

Format your response as a JSON object with these categories.

Text: {TEXT}""",
                "system_prompt": "You are a financial analysis expert. Provide comprehensive, accurate analysis of financial texts and return results in valid JSON format.",
                "temperature": 0.1,
                "max_tokens": 1000,
                "output_format": "json"
            }
        }
        
        if template_name not in templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        return templates[template_name]
    
    def _extract_json_from_text(self, text: str) -> Optional[str]:
        """Extract JSON from text that might contain non-JSON content"""
        import re
        json_pattern = r'\{(?:[^{}]|(?:\{(?:[^{}]|(?:\{[^{}]*\}))*\}))*\}'
        match = re.search(json_pattern, text)
        if match:
            return match.group(0)
        return None


# Example usage
if __name__ == "__main__":
    # This is just for testing
    llm = LLMInterface()
    response = llm.generate_response("What is the capital of France?")
    print(response)
