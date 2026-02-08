"""Tests for the retrieval module."""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestRegulatoryRetriever:
    """Test cases for regulatory document retrieval."""
    
    def test_format_context_for_llm_empty(self):
        """Test formatting with no chunks."""
        from src.retrieval.retriever import RegulatoryRetriever
        
        # Mock the vector DB to avoid actual initialization
        with patch.object(RegulatoryRetriever, '__init__', lambda x, y=None: None):
            retriever = RegulatoryRetriever()
            retriever.db = Mock()
            
            result = retriever.format_context_for_llm([])
            assert "No specific regulatory context" in result
    
    def test_format_context_for_llm_with_chunks(self):
        """Test formatting with sample chunks."""
        from src.retrieval.retriever import RegulatoryRetriever
        
        with patch.object(RegulatoryRetriever, '__init__', lambda x, y=None: None):
            retriever = RegulatoryRetriever()
            retriever.db = Mock()
            
            chunks = [
                {
                    "chunk_id": "CRR_36_1",
                    "source": "CRR Article 36",
                    "topic": "Deductions from CET1",
                    "text": "Sample regulatory text about deductions.",
                    "similarity_score": 0.85
                }
            ]
            
            result = retriever.format_context_for_llm(chunks)
            
            assert "CRR Article 36" in result
            assert "Deductions from CET1" in result
            assert "Sample regulatory text" in result
    
    def test_get_citations(self):
        """Test citation extraction."""
        from src.retrieval.retriever import RegulatoryRetriever
        
        with patch.object(RegulatoryRetriever, '__init__', lambda x, y=None: None):
            retriever = RegulatoryRetriever()
            retriever.db = Mock()
            
            chunks = [
                {
                    "chunk_id": "CRR_26_1",
                    "source": "CRR Article 26",
                    "topic": "CET1 Items"
                },
                {
                    "chunk_id": "CRR_36_1",
                    "source": "CRR Article 36",
                    "topic": "Deductions"
                }
            ]
            
            citations = retriever.get_citations(chunks)
            
            assert len(citations) == 2
            assert citations[0]["source"] == "CRR Article 26"
            assert citations[1]["chunk_id"] == "CRR_36_1"


class TestLoadChunks:
    """Test chunk loading functionality."""
    
    def test_load_chunks_from_valid_file(self, tmp_path):
        """Test loading chunks from a valid JSON file."""
        from src.retrieval.vector_db import load_chunks_from_file
        
        # Create a test file
        test_data = {
            "chunks": [
                {
                    "chunk_id": "TEST_1",
                    "source": "Test Source",
                    "topic": "Test Topic",
                    "text": "Test text content",
                    "keywords": ["test"]
                }
            ]
        }
        
        test_file = tmp_path / "test_chunks.json"
        import json
        with open(test_file, "w") as f:
            json.dump(test_data, f)
        
        chunks = load_chunks_from_file(test_file)
        
        assert len(chunks) == 1
        assert chunks[0]["chunk_id"] == "TEST_1"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
