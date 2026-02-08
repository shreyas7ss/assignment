"""Utility functions for COREP CA1 assistant."""

import json
from pathlib import Path
from typing import Dict, Any, List

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCHEMAS_DIR, TEST_SCENARIOS_DIR


def load_schema() -> Dict[str, Any]:
    """Load the CA1 schema."""
    schema_path = SCHEMAS_DIR / "ca1_schema.json"
    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_test_scenarios() -> List[Dict[str, Any]]:
    """Load all test scenarios."""
    scenarios_path = TEST_SCENARIOS_DIR / "scenarios.json"
    with open(scenarios_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("scenarios", [])


def get_scenario_by_id(scenario_id: str) -> Dict[str, Any]:
    """Get a specific scenario by ID."""
    scenarios = load_test_scenarios()
    for scenario in scenarios:
        if scenario.get("scenario_id") == scenario_id:
            return scenario
    return None


def format_currency(value: float, currency: str = "GBP") -> str:
    """Format a value as currency."""
    if currency == "GBP":
        return f"£{value:,.0f}"
    return f"{value:,.0f} {currency}"


def calculate_accuracy(
    actual: Dict[str, Any], 
    expected: Dict[str, Any]
) -> Dict[str, Any]:
    """Calculate accuracy metrics between actual and expected output.
    
    Args:
        actual: Generated field values
        expected: Expected field values
    
    Returns:
        Accuracy metrics dictionary
    """
    if not expected:
        return {"accuracy": 0, "correct": 0, "total": 0, "details": []}
    
    correct = 0
    total = len(expected)
    details = []
    
    for field_code, expected_value in expected.items():
        actual_value = actual.get(field_code)
        
        is_correct = actual_value == expected_value
        if is_correct:
            correct += 1
        
        details.append({
            "field": field_code,
            "expected": expected_value,
            "actual": actual_value,
            "correct": is_correct
        })
    
    return {
        "accuracy": (correct / total * 100) if total > 0 else 0,
        "correct": correct,
        "total": total,
        "details": details
    }
