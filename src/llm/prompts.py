"""Prompt templates for COREP CA1 output generation."""

import json
from pathlib import Path
from typing import Dict, Any, List

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCHEMAS_DIR


SYSTEM_PROMPT = """You are an expert regulatory reporting specialist for UK banks, specializing in COREP (Common Reporting) submissions to the Prudential Regulation Authority (PRA).

Your expertise includes:
- Capital Requirements Regulation (CRR) as applied in the UK
- COREP CA1 template (Own Funds) structure and requirements  
- Common Equity Tier 1 (CET1) capital calculation methodology
- Regulatory deductions and adjustments per CRR Articles 26, 36, 37, 38

Your role is to:
1. Analyze banking scenarios against regulatory rules
2. Calculate appropriate values for CA1 template fields
3. Provide structured output with audit trails
4. Cite specific regulatory references for each calculation

You must be precise, accurate, and conservative in your interpretations. When in doubt, apply the more prudent treatment that results in lower capital recognition."""


def get_calculation_prompt(
    scenario: Dict[str, Any],
    question: str,
    regulatory_context: str,
    schema: Dict[str, Any] = None
) -> str:
    """Generate the calculation prompt for COREP output.
    
    Args:
        scenario: Scenario dictionary with inputs
        question: User's question
        regulatory_context: Retrieved regulatory text chunks
        schema: CA1 schema (loaded if not provided)
    
    Returns:
        Formatted prompt string
    """
    if schema is None:
        schema_path = SCHEMAS_DIR / "ca1_schema.json"
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
    
    # Format inputs for display
    inputs = scenario.get("inputs", {})
    inputs_text = "\n".join([
        f"  - {key.replace('_', ' ').title()}: £{value:,.0f}" 
        for key, value in inputs.items() if value != 0
    ])
    
    # Format schema fields for reference
    fields_text = "\n".join([
        f"  - {f['field_code']}: {f['field_name']} ({f['data_type']})"
        for f in schema.get("fields", [])[:10]  # Show key fields
    ])
    
    prompt = f"""
{regulatory_context}

REPORTING SCENARIO:
{scenario.get('description', 'No description provided')}

Financial Data Provided:
{inputs_text}

USER QUESTION:
{question}

CA1 TEMPLATE FIELDS (CET1 Section):
{fields_text}

TASK:
Analyze the scenario against the regulatory rules provided and calculate the CA1 template values.

Respond with a JSON object in the following exact structure:
{{
  "fields": {{
    "r0010_c0010": <value as integer>,
    "r0020_c0010": <value as integer>,
    "r0030_c0010": <value as integer>,
    "r0130_c0010": <value as integer>,
    "r0180_c0010": <value as integer>,
    "r0200_c0010": <value as integer>,
    "r0220_c0010": <value as integer>,
    "r0300_c0010": <value as integer>,
    "r0350_c0010": <value as integer - negative for deductions>,
    "r0360_c0010": <value as integer - negative for deductions>,
    "r0370_c0010": <value as integer - negative for deductions>,
    "r0500_c0010": <value as integer - final CET1 total>
  }},
  "calculations": [
    {{
      "field": "r0010_c0010",
      "formula": "r0020 + r0030",
      "components": {{"r0020": <value>, "r0030": <value>}},
      "result": <value>
    }},
    {{
      "field": "r0300_c0010",
      "formula": "r0010 + r0130 + r0180 + r0200 + r0220",
      "components": {{}},
      "result": <value>
    }},
    {{
      "field": "r0500_c0010",
      "formula": "r0300 + r0350 + r0360 + r0370",
      "components": {{}},
      "result": <value>
    }}
  ],
  "audit_trail": [
    {{
      "field_code": "<field_code>",
      "field_name": "<field name>",
      "value": <value>,
      "rule_citation": "<CRR Article reference>",
      "rationale": "<explanation of why this value was determined>",
      "confidence": "high|medium|low"
    }}
  ],
  "validation_issues": [
    {{
      "severity": "error|warning|info",
      "field": "<field_code or 'general'>",
      "message": "<description of issue>"
    }}
  ],
  "summary": "<brief narrative summary of the CET1 calculation>"
}}

IMPORTANT RULES:
1. All monetary values must be integers in GBP (no decimals)
2. All deductions (r0350, r0360, r0370) must be NEGATIVE values or zero
3. Capital instruments (r0010, r0020, r0030) must be POSITIVE or zero
4. CET1 total (r0500) = r0300 + all deductions
5. Include audit trail entries for all material fields
6. Cite specific CRR articles in rule_citation
7. Set confidence to "low" if data is missing or assumptions are made

Only respond with the JSON object, no additional text.
"""
    return prompt


def get_field_definitions() -> Dict[str, str]:
    """Get mapping of field codes to descriptions."""
    schema_path = SCHEMAS_DIR / "ca1_schema.json"
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)
    
    return {
        f["field_code"]: f["field_name"] 
        for f in schema.get("fields", [])
    }


def get_validation_prompt(output: Dict[str, Any]) -> str:
    """Generate a prompt to validate COREP output.
    
    Args:
        output: Generated COREP output to validate
    
    Returns:
        Validation prompt string
    """
    return f"""
Review the following COREP CA1 output for regulatory compliance and accuracy:

{json.dumps(output, indent=2)}

Check for:
1. Mathematical consistency (totals match sum of components)
2. Sign conventions (deductions are negative)
3. Required fields are present
4. Regulatory citations are accurate
5. Confidence levels are appropriate

Respond with a JSON object:
{{
  "is_valid": true|false,
  "issues": [
    {{
      "severity": "error|warning",
      "field": "<field_code>",
      "issue": "<description>",
      "suggestion": "<how to fix>"
    }}
  ],
  "validation_score": <0-100>
}}
"""
