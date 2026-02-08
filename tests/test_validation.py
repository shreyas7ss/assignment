"""Tests for the validation module."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.validation import COREPValidator, validate_corep_output, Severity


class TestCOREPValidator:
    """Test cases for COREP validation."""
    
    @pytest.fixture
    def validator(self):
        """Create a validator instance."""
        return COREPValidator()
    
    @pytest.fixture
    def valid_output(self):
        """A valid COREP output."""
        return {
            "fields": {
                "r0010_c0010": 600000000,
                "r0020_c0010": 500000000,
                "r0030_c0010": 100000000,
                "r0130_c0010": 250000000,
                "r0180_c0010": 0,
                "r0200_c0010": 50000000,
                "r0220_c0010": 0,
                "r0300_c0010": 900000000,
                "r0350_c0010": 0,
                "r0360_c0010": 0,
                "r0370_c0010": 0,
                "r0500_c0010": 900000000
            }
        }
    
    def test_valid_output_passes(self, validator, valid_output):
        """Test that valid output passes validation."""
        issues = validator.validate(valid_output)
        errors = [i for i in issues if i.severity == Severity.ERROR]
        assert len(errors) == 0
    
    def test_positive_deduction_fails(self, validator, valid_output):
        """Test that positive deductions are flagged."""
        valid_output["fields"]["r0350_c0010"] = 30000000  # Should be negative
        issues = validator.validate(valid_output)
        
        deduction_errors = [
            i for i in issues 
            if i.rule_id == "DEDUCTION_SIGN_CHECK"
        ]
        assert len(deduction_errors) > 0
    
    def test_negative_capital_fails(self, validator, valid_output):
        """Test that negative capital instruments are flagged."""
        valid_output["fields"]["r0010_c0010"] = -100000000  # Should be positive
        issues = validator.validate(valid_output)
        
        capital_errors = [
            i for i in issues 
            if i.rule_id == "CAPITAL_POSITIVE_CHECK"
        ]
        assert len(capital_errors) > 0
    
    def test_cet1_total_mismatch_fails(self, validator, valid_output):
        """Test that incorrect CET1 total is flagged."""
        valid_output["fields"]["r0500_c0010"] = 999999999  # Wrong total
        issues = validator.validate(valid_output)
        
        total_errors = [
            i for i in issues 
            if i.rule_id == "CET1_TOTAL_CHECK"
        ]
        assert len(total_errors) > 0
    
    def test_with_deductions(self, validator):
        """Test validation with deductions."""
        output = {
            "fields": {
                "r0010_c0010": 600000000,
                "r0020_c0010": 500000000,
                "r0030_c0010": 100000000,
                "r0130_c0010": 250000000,
                "r0200_c0010": 50000000,
                "r0300_c0010": 900000000,
                "r0350_c0010": -30000000,  # Goodwill deduction
                "r0360_c0010": 0,
                "r0370_c0010": 0,
                "r0500_c0010": 870000000  # 900m - 30m
            }
        }
        
        issues = validator.validate(output)
        errors = [i for i in issues if i.severity == Severity.ERROR]
        assert len(errors) == 0
    
    def test_validation_summary(self, validator, valid_output):
        """Test validation summary generation."""
        issues = validator.validate(valid_output)
        summary = validator.get_validation_summary(issues)
        
        assert "is_valid" in summary
        assert "total_issues" in summary
        assert summary["is_valid"] == True


class TestValidateConvenience:
    """Test the convenience function."""
    
    def test_validate_corep_output_function(self):
        """Test the convenience function."""
        output = {
            "fields": {
                "r0010_c0010": 500000000,
                "r0130_c0010": 200000000,
                "r0300_c0010": 700000000,
                "r0500_c0010": 700000000
            }
        }
        
        result = validate_corep_output(output)
        
        assert "is_valid" in result
        assert "errors" in result
        assert "warnings" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
