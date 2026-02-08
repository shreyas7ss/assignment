"""Validation module for COREP CA1 output."""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCHEMAS_DIR


class Severity(Enum):
    """Validation issue severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationIssue:
    """Represents a validation issue found in COREP output."""
    severity: Severity
    field: str
    message: str
    rule_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "severity": self.severity.value,
            "field": self.field,
            "message": self.message,
            "rule_id": self.rule_id
        }


class COREPValidator:
    """Validator for COREP CA1 output."""
    
    def __init__(self, schema_path: Path = None):
        """Initialize the validator with CA1 schema.
        
        Args:
            schema_path: Path to CA1 schema JSON (default from config)
        """
        if schema_path is None:
            schema_path = SCHEMAS_DIR / "ca1_schema.json"
        
        with open(schema_path, "r", encoding="utf-8") as f:
            self.schema = json.load(f)
        
        self.fields = {f["field_code"]: f for f in self.schema.get("fields", [])}
    
    def validate(self, output: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate COREP output against schema and business rules.
        
        Args:
            output: COREP output dictionary with 'fields' key
        
        Returns:
            List of validation issues found
        """
        issues = []
        
        # Check if output has error
        if "error" in output:
            issues.append(ValidationIssue(
                severity=Severity.ERROR,
                field="general",
                message=f"Output generation error: {output['error']}"
            ))
            return issues
        
        fields = output.get("fields", {})
        
        # Run all validation checks
        issues.extend(self._validate_required_fields(fields))
        issues.extend(self._validate_data_types(fields))
        issues.extend(self._validate_deduction_signs(fields))
        issues.extend(self._validate_capital_positive(fields))
        issues.extend(self._validate_cet1_total(fields))
        issues.extend(self._validate_capital_instruments_sum(fields))
        
        return issues
    
    def _validate_required_fields(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Check that all required fields are present."""
        issues = []
        
        for field_code, field_def in self.fields.items():
            validation = field_def.get("validation", {})
            if validation.get("required", False) and field_code not in fields:
                issues.append(ValidationIssue(
                    severity=Severity.ERROR,
                    field=field_code,
                    message=f"Required field '{field_def['field_name']}' is missing",
                    rule_id="REQUIRED_FIELD"
                ))
        
        return issues
    
    def _validate_data_types(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate that field values are correct data types."""
        issues = []
        
        for field_code, value in fields.items():
            if field_code not in self.fields:
                continue
            
            field_def = self.fields[field_code]
            if field_def.get("data_type") == "monetary":
                if not isinstance(value, (int, float)):
                    issues.append(ValidationIssue(
                        severity=Severity.ERROR,
                        field=field_code,
                        message=f"Field '{field_def['field_name']}' must be a numeric value",
                        rule_id="DATA_TYPE"
                    ))
        
        return issues
    
    def _validate_deduction_signs(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Check that deduction fields are negative or zero."""
        issues = []
        deduction_fields = ["r0350_c0010", "r0360_c0010", "r0370_c0010", 
                           "r0380_c0010", "r0390_c0010", "r0400_c0010"]
        
        for field_code in deduction_fields:
            if field_code in fields:
                value = fields[field_code]
                if isinstance(value, (int, float)) and value > 0:
                    issues.append(ValidationIssue(
                        severity=Severity.ERROR,
                        field=field_code,
                        message=f"Deduction field must be negative or zero, got {value:,.0f}",
                        rule_id="DEDUCTION_SIGN_CHECK"
                    ))
        
        return issues
    
    def _validate_capital_positive(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Check that capital instrument fields are non-negative."""
        issues = []
        capital_fields = ["r0010_c0010", "r0020_c0010", "r0030_c0010"]
        
        for field_code in capital_fields:
            if field_code in fields:
                value = fields[field_code]
                if isinstance(value, (int, float)) and value < 0:
                    issues.append(ValidationIssue(
                        severity=Severity.ERROR,
                        field=field_code,
                        message=f"Capital instrument field must be non-negative, got {value:,.0f}",
                        rule_id="CAPITAL_POSITIVE_CHECK"
                    ))
        
        return issues
    
    def _validate_cet1_total(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate CET1 total equals components minus deductions."""
        issues = []
        
        # Get component values (default to 0 if missing)
        r0300 = fields.get("r0300_c0010", 0) or 0
        r0350 = fields.get("r0350_c0010", 0) or 0
        r0360 = fields.get("r0360_c0010", 0) or 0
        r0370 = fields.get("r0370_c0010", 0) or 0
        r0380 = fields.get("r0380_c0010", 0) or 0
        r0390 = fields.get("r0390_c0010", 0) or 0
        r0400 = fields.get("r0400_c0010", 0) or 0
        r0500 = fields.get("r0500_c0010", 0) or 0
        
        expected_total = r0300 + r0350 + r0360 + r0370 + r0380 + r0390 + r0400
        
        if r0500 != expected_total:
            issues.append(ValidationIssue(
                severity=Severity.ERROR,
                field="r0500_c0010",
                message=f"CET1 total ({r0500:,.0f}) does not match calculated sum ({expected_total:,.0f})",
                rule_id="CET1_TOTAL_CHECK"
            ))
        
        return issues
    
    def _validate_capital_instruments_sum(self, fields: Dict[str, Any]) -> List[ValidationIssue]:
        """Validate capital instruments = paid up + share premium."""
        issues = []
        
        r0010 = fields.get("r0010_c0010", 0) or 0
        r0020 = fields.get("r0020_c0010", 0) or 0
        r0030 = fields.get("r0030_c0010", 0) or 0
        
        expected = r0020 + r0030
        
        if r0010 != expected:
            issues.append(ValidationIssue(
                severity=Severity.WARNING,
                field="r0010_c0010",
                message=f"Capital instruments ({r0010:,.0f}) does not equal paid up ({r0020:,.0f}) + premium ({r0030:,.0f})",
                rule_id="CAPITAL_INSTRUMENTS_SUM"
            ))
        
        return issues
    
    def get_validation_summary(self, issues: List[ValidationIssue]) -> Dict[str, Any]:
        """Generate a summary of validation results.
        
        Args:
            issues: List of validation issues
        
        Returns:
            Summary dictionary with counts and status
        """
        error_count = sum(1 for i in issues if i.severity == Severity.ERROR)
        warning_count = sum(1 for i in issues if i.severity == Severity.WARNING)
        info_count = sum(1 for i in issues if i.severity == Severity.INFO)
        
        return {
            "is_valid": error_count == 0,
            "total_issues": len(issues),
            "errors": error_count,
            "warnings": warning_count,
            "info": info_count,
            "issues": [i.to_dict() for i in issues]
        }


def validate_corep_output(output: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function to validate COREP output.
    
    Args:
        output: COREP output dictionary
    
    Returns:
        Validation summary dictionary
    """
    validator = COREPValidator()
    issues = validator.validate(output)
    return validator.get_validation_summary(issues)


if __name__ == "__main__":
    # Test validation
    test_output = {
        "fields": {
            "r0010_c0010": 600000000,
            "r0020_c0010": 500000000,
            "r0030_c0010": 100000000,
            "r0130_c0010": 250000000,
            "r0180_c0010": 0,
            "r0200_c0010": 50000000,
            "r0220_c0010": 0,
            "r0300_c0010": 900000000,
            "r0350_c0010": -30000000,
            "r0360_c0010": 0,
            "r0370_c0010": 0,
            "r0500_c0010": 870000000
        }
    }
    
    result = validate_corep_output(test_output)
    print(json.dumps(result, indent=2))
