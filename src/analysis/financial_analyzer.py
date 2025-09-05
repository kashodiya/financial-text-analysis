

"""
Financial Analyzer Module for Financial Text Analysis System

This module provides various financial text analysis capabilities including:
- Sentiment analysis
- Clarity assessment
- Temporality analysis
- Topic modeling
"""

import json
from typing import Dict, List, Any, Optional, Union
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

from ..preprocessing.document_processor import DocumentSegment
from ..models.llm_interface import LLMInterface


class FinancialAnalyzer:
    """Financial text analyzer using LLMs"""
    
    def __init__(self, llm_interface: Optional[LLMInterface] = None):
        """
        Initialize the financial analyzer
        
        Args:
            llm_interface: LLM interface to use (creates a new one if None)
        """
        self.llm = llm_interface or LLMInterface()
    
    def analyze_sentiment(self, text: str, method: str = "few_shot") -> Dict[str, Any]:
        """
        Analyze sentiment of financial text
        
        Args:
            text: The text to analyze
            method: Analysis method ("zero_shot", "few_shot", or "cot")
            
        Returns:
            Dictionary with sentiment analysis results
        """
        template_name = f"sentiment_{method}"
        
        result = self.llm.analyze_with_prompt_template(text, template_name)
        
        # Parse the result if it's not already structured
        if isinstance(result, str):
            # Extract sentiment classification
            sentiment = None
            if "positive" in result.lower():
                sentiment = "positive"
            elif "negative" in result.lower():
                sentiment = "negative"
            elif "neutral" in result.lower():
                sentiment = "neutral"
            
            # Create structured output
            return {
                "sentiment": sentiment,
                "explanation": result,
                "method": method
            }
        
        return result
    
    def analyze_clarity(self, text: str) -> Dict[str, Any]:
        """
        Analyze clarity of financial text
        
        Args:
            text: The text to analyze
            
        Returns:
            Dictionary with clarity analysis results
        """
        result = self.llm.analyze_with_prompt_template(text, "clarity_analysis")
        
        # Parse the result if it's not already structured
        if isinstance(result, str):
            # Extract clarity rating (1-5)
            import re
            rating_match = re.search(r'(\d+)(?:/5)?', result)
            rating = int(rating_match.group(1)) if rating_match else None
            
            # Create structured output
            return {
                "clarity_rating": rating,
                "explanation": result
            }
        
        return result
    
    def analyze_temporality(self, text: str) -> Dict[str, Any]:
        """
        Analyze temporal orientation of financial text
        
        Args:
            text: The text to analyze
            
        Returns:
            Dictionary with temporality analysis results
        """
        result = self.llm.analyze_with_prompt_template(text, "temporality_analysis")
        
        # Parse the result if it's not already structured
        if isinstance(result, str):
            # Extract temporal orientation
            temporal_orientation = None
            if "past" in result.lower():
                temporal_orientation = "past"
            elif "present" in result.lower():
                temporal_orientation = "present"
            elif "future" in result.lower():
                temporal_orientation = "future"
            
            # Create structured output
            return {
                "temporal_orientation": temporal_orientation,
                "explanation": result
            }
        
        return result
    
    def extract_topics(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract topics from financial text
        
        Args:
            text: The text to analyze
            
        Returns:
            List of topics with labels and explanations
        """
        result = self.llm.analyze_with_prompt_template(text, "topic_extraction")
        
        # Ensure we have a structured result
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except json.JSONDecodeError:
                # If parsing fails, return a basic structure
                return [{"label": "parsing_error", "explanation": "Failed to parse topics"}]
        
        # Extract topics from the result
        topics = result.get("topics", [])
        if not topics and isinstance(result, list):
            topics = result
        
        return topics
    
    def comprehensive_analysis(self, text: str) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of financial text
        
        Args:
            text: The text to analyze
            
        Returns:
            Dictionary with comprehensive analysis results
        """
        result = self.llm.analyze_with_prompt_template(text, "comprehensive_analysis")
        
        # Ensure we have a structured result
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except json.JSONDecodeError:
                # If parsing fails, return a basic structure with raw text
                return {
                    "error": "Failed to parse comprehensive analysis",
                    "raw_result": result
                }
        
        return result
    
    def batch_analyze_segments(self, segments: List[DocumentSegment], 
                              analysis_types: List[str] = None) -> List[Dict[str, Any]]:
        """
        Analyze a batch of document segments
        
        Args:
            segments: List of document segments to analyze
            analysis_types: Types of analysis to perform (default: all)
            
        Returns:
            List of analysis results for each segment
        """
        if analysis_types is None:
            analysis_types = ["sentiment", "clarity", "temporality", "topics"]
        
        results = []
        
        for segment in segments:
            # Initialize result with segment metadata
            result = {
                "segment_id": segment.segment_id,
                "speaker": segment.speaker,
                "role": segment.role,
                "segment_type": segment.segment_type,
                "metadata": segment.metadata
            }
            
            # Perform requested analyses
            if "sentiment" in analysis_types:
                result["sentiment"] = self.analyze_sentiment(segment.text)
            
            if "clarity" in analysis_types:
                result["clarity"] = self.analyze_clarity(segment.text)
            
            if "temporality" in analysis_types:
                result["temporality"] = self.analyze_temporality(segment.text)
            
            if "topics" in analysis_types:
                result["topics"] = self.extract_topics(segment.text)
            
            if "comprehensive" in analysis_types:
                result["comprehensive"] = self.comprehensive_analysis(segment.text)
            
            results.append(result)
        
        return results


class AnalysisAggregator:
    """Aggregates and summarizes analysis results"""
    
    @staticmethod
    def aggregate_sentiment(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate sentiment analysis results"""
        sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
        
        for result in results:
            if "sentiment" in result and "sentiment" in result["sentiment"]:
                sentiment = result["sentiment"]["sentiment"]
                if sentiment in sentiment_counts:
                    sentiment_counts[sentiment] += 1
        
        total = sum(sentiment_counts.values())
        if total == 0:
            return {"error": "No valid sentiment data found"}
        
        # Calculate percentages
        sentiment_percentages = {
            k: round(v * 100 / total, 1) for k, v in sentiment_counts.items()
        }
        
        # Determine overall sentiment
        max_sentiment = max(sentiment_counts.items(), key=lambda x: x[1])[0]
        
        return {
            "overall_sentiment": max_sentiment,
            "sentiment_distribution": sentiment_counts,
            "sentiment_percentages": sentiment_percentages,
            "total_segments": total
        }
    
    @staticmethod
    def aggregate_clarity(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate clarity analysis results"""
        clarity_ratings = []
        
        for result in results:
            if "clarity" in result and "clarity_rating" in result["clarity"]:
                rating = result["clarity"]["clarity_rating"]
                if rating is not None:
                    clarity_ratings.append(rating)
        
        if not clarity_ratings:
            return {"error": "No valid clarity data found"}
        
        # Calculate statistics
        avg_clarity = sum(clarity_ratings) / len(clarity_ratings)
        min_clarity = min(clarity_ratings)
        max_clarity = max(clarity_ratings)
        
        # Count ratings
        rating_counts = {}
        for rating in range(1, 6):
            rating_counts[rating] = clarity_ratings.count(rating)
        
        return {
            "average_clarity": round(avg_clarity, 2),
            "min_clarity": min_clarity,
            "max_clarity": max_clarity,
            "rating_distribution": rating_counts,
            "total_segments": len(clarity_ratings)
        }
    
    @staticmethod
    def aggregate_temporality(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate temporality analysis results"""
        temporality_counts = {"past": 0, "present": 0, "future": 0}
        
        for result in results:
            if "temporality" in result and "temporal_orientation" in result["temporality"]:
                orientation = result["temporality"]["temporal_orientation"]
                if orientation in temporality_counts:
                    temporality_counts[orientation] += 1
        
        total = sum(temporality_counts.values())
        if total == 0:
            return {"error": "No valid temporality data found"}
        
        # Calculate percentages
        temporality_percentages = {
            k: round(v * 100 / total, 1) for k, v in temporality_counts.items()
        }
        
        # Determine primary orientation
        primary_orientation = max(temporality_counts.items(), key=lambda x: x[1])[0]
        
        return {
            "primary_orientation": primary_orientation,
            "orientation_distribution": temporality_counts,
            "orientation_percentages": temporality_percentages,
            "total_segments": total
        }
    
    @staticmethod
    def aggregate_topics(results: List[Dict[str, Any]], top_n: int = 10) -> Dict[str, Any]:
        """Aggregate topic analysis results"""
        all_topics = []
        
        for result in results:
            if "topics" in result and isinstance(result["topics"], list):
                for topic in result["topics"]:
                    if isinstance(topic, dict) and "label" in topic:
                        all_topics.append(topic["label"].lower())
        
        if not all_topics:
            return {"error": "No valid topic data found"}
        
        # Count topic occurrences
        topic_counts = {}
        for topic in all_topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        # Get top N topics
        top_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        return {
            "top_topics": [{"label": t[0], "count": t[1]} for t in top_topics],
            "total_topics": len(topic_counts),
            "unique_topics": list(topic_counts.keys())
        }
    
    @staticmethod
    def aggregate_by_speaker(results: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """Aggregate analysis results by speaker"""
        speaker_results = {}
        
        for result in results:
            speaker = result.get("speaker", "Unknown")
            if speaker not in speaker_results:
                speaker_results[speaker] = {
                    "segments": [],
                    "sentiment_counts": {"positive": 0, "neutral": 0, "negative": 0},
                    "clarity_ratings": [],
                    "temporality_counts": {"past": 0, "present": 0, "future": 0},
                    "topics": []
                }
            
            # Add segment ID
            speaker_results[speaker]["segments"].append(result["segment_id"])
            
            # Add sentiment
            if "sentiment" in result and "sentiment" in result["sentiment"]:
                sentiment = result["sentiment"]["sentiment"]
                if sentiment in speaker_results[speaker]["sentiment_counts"]:
                    speaker_results[speaker]["sentiment_counts"][sentiment] += 1
            
            # Add clarity
            if "clarity" in result and "clarity_rating" in result["clarity"]:
                rating = result["clarity"]["clarity_rating"]
                if rating is not None:
                    speaker_results[speaker]["clarity_ratings"].append(rating)
            
            # Add temporality
            if "temporality" in result and "temporal_orientation" in result["temporality"]:
                orientation = result["temporality"]["temporal_orientation"]
                if orientation in speaker_results[speaker]["temporality_counts"]:
                    speaker_results[speaker]["temporality_counts"][orientation] += 1
            
            # Add topics
            if "topics" in result and isinstance(result["topics"], list):
                for topic in result["topics"]:
                    if isinstance(topic, dict) and "label" in topic:
                        speaker_results[speaker]["topics"].append(topic["label"].lower())
        
        # Calculate aggregated metrics for each speaker
        for speaker, data in speaker_results.items():
            # Calculate average clarity
            clarity_ratings = data["clarity_ratings"]
            if clarity_ratings:
                data["average_clarity"] = round(sum(clarity_ratings) / len(clarity_ratings), 2)
            else:
                data["average_clarity"] = None
            
            # Calculate primary sentiment
            sentiment_counts = data["sentiment_counts"]
            if sum(sentiment_counts.values()) > 0:
                data["primary_sentiment"] = max(sentiment_counts.items(), key=lambda x: x[1])[0]
            else:
                data["primary_sentiment"] = None
            
            # Calculate primary temporality
            temporality_counts = data["temporality_counts"]
            if sum(temporality_counts.values()) > 0:
                data["primary_temporality"] = max(temporality_counts.items(), key=lambda x: x[1])[0]
            else:
                data["primary_temporality"] = None
            
            # Calculate top topics
            topic_counts = {}
            for topic in data["topics"]:
                topic_counts[topic] = topic_counts.get(topic, 0) + 1
            
            top_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            data["top_topics"] = [{"label": t[0], "count": t[1]} for t in top_topics]
            
            # Count segments
            data["segment_count"] = len(data["segments"])
        
        return speaker_results

