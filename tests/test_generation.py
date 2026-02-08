"""Tests for the generation module."""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestPrompts:
    """Test prompt generation."""
    
    def test_get_calculation_prompt(self):
        """Test calculation prompt generation."""
        from src.llm.prompts import get_calculation_prompt
        
        scenario = {
            "description": "Test scenario",
            "inputs": {
                "ordinary_share_capital": 500000000,
                "goodwill": 30000000
            }
        }
        
        prompt = get_calculation_prompt(
            scenario=scenario,
            question="Calculate CET1",
            regulatory_context="Test regulatory context"
        )
        
        assert "Test scenario" in prompt
        assert "Calculate CET1" in prompt
        assert "Test regulatory context" in prompt
        assert "JSON" in prompt
    
    def test_get_field_definitions(self):
        """Test field definitions retrieval."""
        from src.llm.prompts import get_field_definitions
        
        fields = get_field_definitions()
        
        assert "r0010_c0010" in fields
        assert "r0500_c0010" in fields
        assert "Capital" in fields["r0010_c0010"] or "capital" in fields["r0010_c0010"]


class TestCOREPGenerator:
    """Test COREP output generation."""
    
    def test_format_regulatory_context_empty(self):
        """Test formatting with no chunks."""
        from src.llm.generator import COREPGenerator
        
        with patch.object(COREPGenerator, '__init__', lambda x: None):
            generator = COREPGenerator()
            generator.client = Mock()
            
            result = generator._format_regulatory_context([])
            assert "No specific regulatory context" in result
    
    def test_format_regulatory_context_with_chunks(self):
        """Test formatting with sample chunks."""
        from src.llm.generator import COREPGenerator
        
        with patch.object(COREPGenerator, '__init__', lambda x: None):
            generator = COREPGenerator()
            generator.client = Mock()
            
            chunks = [
                {
                    "source": "CRR Article 26",
                    "topic": "CET1 Items",
                    "text": "Test regulatory content"
                }
            ]
            
            result = generator._format_regulatory_context(chunks)
            
            assert "CRR Article 26" in result
            assert "CET1 Items" in result


class TestScenarioProcessing:
    """Test scenario processing utilities."""
    
    def test_accuracy_calculation(self):
        """Test accuracy calculation utility."""
        from src.utils import calculate_accuracy
        
        actual = {
            "r0010_c0010": 600000000,
            "r0130_c0010": 250000000,
            "r0500_c0010": 850000000
        }
        
        expected = {
            "r0010_c0010": 600000000,
            "r0130_c0010": 250000000,
            "r0500_c0010": 850000000
        }
        
        result = calculate_accuracy(actual, expected)
        
        assert result["accuracy"] == 100.0
        assert result["correct"] == 3
        assert result["total"] == 3
    
    def test_accuracy_calculation_partial(self):
        """Test partial accuracy calculation."""
        from src.utils import calculate_accuracy
        
        actual = {
            "r0010_c0010": 600000000,
            "r0130_c0010": 200000000,  # Wrong
            "r0500_c0010": 850000000
        }
        
        expected = {
            "r0010_c0010": 600000000,
            "r0130_c0010": 250000000,
            "r0500_c0010": 850000000
        }
        
        result = calculate_accuracy(actual, expected)
        
        assert result["accuracy"] < 100.0
        assert result["correct"] == 2
        assert result["total"] == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
