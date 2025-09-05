
"""
Document Processor Module for Financial Text Analysis System

This module handles the preprocessing of financial documents including:
- Text extraction from various formats
- Document segmentation
- Speaker attribution
- Metadata extraction
"""

import os
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class DocumentSegment:
    """Class for storing document segments with metadata"""
    segment_id: str
    text: str
    speaker: Optional[str] = None
    role: Optional[str] = None
    segment_type: str = "body"  # header, body, qa, etc.
    metadata: Dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class DocumentProcessor:
    """Base class for document processing"""
    
    def __init__(self):
        pass
    
    def process_file(self, file_path: str) -> List[DocumentSegment]:
        """Process a file and return a list of document segments"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Determine the document type based on content or file extension
        doc_type = self._determine_document_type(file_path, content)
        
        # Process according to document type
        if doc_type == "earnings_call":
            return self._process_earnings_call(content, file_path)
        elif doc_type == "fomc_statement":
            return self._process_fomc_statement(content, file_path)
        elif doc_type == "financial_news":
            return self._process_financial_news(content, file_path)
        else:
            # Generic processing
            return self._process_generic(content, file_path)
    
    def _determine_document_type(self, file_path: str, content: str) -> str:
        """Determine the type of document based on content and filename"""
        filename = os.path.basename(file_path).lower()
        
        # Check filename first
        if "earnings" in filename or "call" in filename:
            return "earnings_call"
        elif "fomc" in filename or "fed" in filename:
            return "fomc_statement"
        elif "news" in filename:
            return "financial_news"
        
        # If filename is not conclusive, check content
        content_sample = content[:1000].lower()
        if "earnings" in content_sample and ("call" in content_sample or "conference" in content_sample):
            return "earnings_call"
        elif "federal reserve" in content_sample or "fomc" in content_sample:
            return "fomc_statement"
        elif any(marker in content_sample for marker in ["by", "reporter", "published"]):
            return "financial_news"
        
        # Default
        return "generic"
    
    def _process_earnings_call(self, content: str, file_path: str) -> List[DocumentSegment]:
        """Process earnings call transcript"""
        segments = []
        
        # Extract metadata
        company_match = re.search(r'^([A-Z\s]+)', content, re.MULTILINE)
        company = company_match.group(1).strip() if company_match else "Unknown Company"
        
        date_match = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})', content)
        date = date_match.group(1) if date_match else "Unknown Date"
        
        # Common metadata for all segments
        common_metadata = {
            "document_type": "earnings_call",
            "company": company,
            "date": date,
            "source_file": os.path.basename(file_path)
        }
        
        # Split by speaker
        speaker_pattern = r'([A-Za-z\s]+)\s*\(([^)]+)\):\s*(.*?)(?=\n[A-Za-z\s]+\s*\([^)]+\):|$)'
        speaker_matches = re.finditer(speaker_pattern, content, re.DOTALL)
        
        for i, match in enumerate(speaker_matches):
            speaker_name = match.group(1).strip()
            speaker_role = match.group(2).strip()
            text = match.group(3).strip()
            
            segment = DocumentSegment(
                segment_id=f"{os.path.basename(file_path)}_segment_{i+1}",
                text=text,
                speaker=speaker_name,
                role=speaker_role,
                segment_type="qa" if "analyst" in speaker_role.lower() else "presentation",
                metadata=common_metadata.copy()
            )
            segments.append(segment)
        
        return segments
    
    def _process_fomc_statement(self, content: str, file_path: str) -> List[DocumentSegment]:
        """Process FOMC statement"""
        # Extract date
        date_match = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})', content)
        date = date_match.group(1) if date_match else "Unknown Date"
        
        # Common metadata
        metadata = {
            "document_type": "fomc_statement",
            "date": date,
            "source_file": os.path.basename(file_path)
        }
        
        # Split into paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        segments = []
        for i, paragraph in enumerate(paragraphs):
            if len(paragraph) < 20:  # Skip very short paragraphs (likely headers)
                continue
                
            segment = DocumentSegment(
                segment_id=f"{os.path.basename(file_path)}_paragraph_{i+1}",
                text=paragraph,
                speaker="Federal Reserve",
                role="Institution",
                segment_type="statement",
                metadata=metadata.copy()
            )
            segments.append(segment)
        
        return segments
    
    def _process_financial_news(self, content: str, file_path: str) -> List[DocumentSegment]:
        """Process financial news article"""
        # Extract title and date
        title_match = re.search(r'#\s*(.*?)$', content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else "Unknown Title"
        
        date_match = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})', content)
        date = date_match.group(1) if date_match else "Unknown Date"
        
        # Extract author
        author_match = re.search(r'By\s+(.*?)$', content, re.MULTILINE)
        author = author_match.group(1).strip() if author_match else "Unknown Author"
        
        # Common metadata
        metadata = {
            "document_type": "financial_news",
            "title": title,
            "date": date,
            "author": author,
            "source_file": os.path.basename(file_path)
        }
        
        # Split into paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        segments = []
        for i, paragraph in enumerate(paragraphs):
            if len(paragraph) < 20 or paragraph.startswith('#') or paragraph.startswith('By '):
                continue
                
            segment = DocumentSegment(
                segment_id=f"{os.path.basename(file_path)}_paragraph_{i+1}",
                text=paragraph,
                speaker=author,
                role="Reporter",
                segment_type="news",
                metadata=metadata.copy()
            )
            segments.append(segment)
        
        return segments
    
    def _process_generic(self, content: str, file_path: str) -> List[DocumentSegment]:
        """Process generic document by splitting into paragraphs"""
        # Common metadata
        metadata = {
            "document_type": "generic",
            "source_file": os.path.basename(file_path)
        }
        
        # Split into paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        segments = []
        for i, paragraph in enumerate(paragraphs):
            if len(paragraph) < 20:  # Skip very short paragraphs
                continue
                
            segment = DocumentSegment(
                segment_id=f"{os.path.basename(file_path)}_paragraph_{i+1}",
                text=paragraph,
                segment_type="body",
                metadata=metadata.copy()
            )
            segments.append(segment)
        
        return segments


def segment_by_token_limit(segments: List[DocumentSegment], max_tokens: int = 1000) -> List[DocumentSegment]:
    """
    Further segment documents to respect token limits
    
    This is a simplified implementation that uses character count as a proxy for tokens.
    In a production system, you would use a proper tokenizer.
    """
    result = []
    
    for segment in segments:
        # Simple approximation: 1 token ≈ 4 characters in English
        approx_tokens = len(segment.text) / 4
        
        if approx_tokens <= max_tokens:
            result.append(segment)
        else:
            # Split into sentences
            sentences = re.split(r'(?<=[.!?])\s+', segment.text)
            current_text = ""
            current_tokens = 0
            sub_segment_count = 1
            
            for sentence in sentences:
                sentence_tokens = len(sentence) / 4
                
                if current_tokens + sentence_tokens > max_tokens:
                    # Create a new segment with accumulated text
                    if current_text:
                        new_segment = DocumentSegment(
                            segment_id=f"{segment.segment_id}_part_{sub_segment_count}",
                            text=current_text.strip(),
                            speaker=segment.speaker,
                            role=segment.role,
                            segment_type=segment.segment_type,
                            metadata=segment.metadata.copy() if segment.metadata else {}
                        )
                        result.append(new_segment)
                        sub_segment_count += 1
                        current_text = sentence
                        current_tokens = sentence_tokens
                else:
                    current_text += " " + sentence if current_text else sentence
                    current_tokens += sentence_tokens
            
            # Add the last accumulated segment if any
            if current_text:
                new_segment = DocumentSegment(
                    segment_id=f"{segment.segment_id}_part_{sub_segment_count}",
                    text=current_text.strip(),
                    speaker=segment.speaker,
                    role=segment.role,
                    segment_type=segment.segment_type,
                    metadata=segment.metadata.copy() if segment.metadata else {}
                )
                result.append(new_segment)
    
    return result
