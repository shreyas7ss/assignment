"""HTML/PDF report generator for COREP CA1 output."""

import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCHEMAS_DIR


class ReportGenerator:
    """Generator for HTML reports from COREP CA1 output."""
    
    def __init__(self, schema_path: Path = None):
        """Initialize the report generator.
        
        Args:
            schema_path: Path to CA1 schema JSON
        """
        if schema_path is None:
            schema_path = SCHEMAS_DIR / "ca1_schema.json"
        
        with open(schema_path, "r", encoding="utf-8") as f:
            self.schema = json.load(f)
        
        self.fields = {f["field_code"]: f for f in self.schema.get("fields", [])}
    
    def generate_html_report(
        self,
        corep_output: Dict[str, Any],
        validation_result: Dict[str, Any] = None,
        scenario: Dict[str, Any] = None
    ) -> str:
        """Generate an HTML report from COREP output.
        
        Args:
            corep_output: COREP output dictionary
            validation_result: Optional validation result
            scenario: Optional scenario information
        
        Returns:
            HTML string
        """
        fields = corep_output.get("fields", {})
        audit_trail = corep_output.get("audit_trail", [])
        
        # Determine validation status
        is_valid = validation_result.get("is_valid", True) if validation_result else True
        status_class = "success" if is_valid else "error"
        status_text = "PASSED" if is_valid else "FAILED"
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>COREP CA1 Report - Own Funds</title>
    <style>
        :root {{
            --primary-color: #1F4E79;
            --success-color: #28a745;
            --warning-color: #ffc107;
            --error-color: #dc3545;
            --light-bg: #f8f9fa;
            --border-color: #dee2e6;
        }}
        
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: var(--primary-color);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2rem;
            margin-bottom: 10px;
        }}
        
        .header .subtitle {{
            opacity: 0.9;
            font-size: 1.1rem;
        }}
        
        .meta-info {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin-top: 15px;
            flex-wrap: wrap;
        }}
        
        .meta-item {{
            background: rgba(255,255,255,0.1);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .status-banner {{
            padding: 15px 20px;
            border-radius: 8px;
            margin-bottom: 25px;
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        
        .status-banner.success {{
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }}
        
        .status-banner.error {{
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }}
        
        .status-icon {{
            font-size: 1.5rem;
        }}
        
        .section {{
            margin-bottom: 30px;
        }}
        
        .section-title {{
            font-size: 1.3rem;
            color: var(--primary-color);
            border-bottom: 2px solid var(--primary-color);
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }}
        
        th {{
            background: var(--primary-color);
            color: white;
            padding: 12px 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid var(--border-color);
        }}
        
        tr:hover {{
            background: var(--light-bg);
        }}
        
        .value-positive {{
            color: var(--success-color);
            font-weight: 600;
        }}
        
        .value-negative {{
            color: var(--error-color);
            font-weight: 600;
        }}
        
        .value-total {{
            background: #e3f2fd;
            font-weight: 700;
            font-size: 1.1rem;
        }}
        
        .row-deduction {{
            background: #fff3e0;
        }}
        
        .audit-card {{
            background: var(--light-bg);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
            border-left: 4px solid var(--primary-color);
        }}
        
        .audit-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        
        .audit-field {{
            font-weight: 600;
            color: var(--primary-color);
        }}
        
        .confidence-badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        
        .confidence-high {{
            background: #d4edda;
            color: #155724;
        }}
        
        .confidence-medium {{
            background: #fff3cd;
            color: #856404;
        }}
        
        .confidence-low {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .citation {{
            font-style: italic;
            color: #666;
            margin-top: 8px;
        }}
        
        .summary {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 8px;
            text-align: center;
        }}
        
        .summary-value {{
            font-size: 2.5rem;
            font-weight: 700;
            margin: 10px 0;
        }}
        
        .footer {{
            background: var(--light-bg);
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9rem;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.5rem;
            }}
            
            .meta-info {{
                flex-direction: column;
                gap: 10px;
            }}
            
            table {{
                font-size: 0.9rem;
            }}
            
            td, th {{
                padding: 8px 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>COREP CA1 Report</h1>
            <div class="subtitle">Own Funds - Common Equity Tier 1 Capital</div>
            <div class="meta-info">
                <span class="meta-item">📅 {datetime.now().strftime('%Y-%m-%d %H:%M')}</span>
                <span class="meta-item">💷 Currency: GBP</span>
                <span class="meta-item">📋 Template: C_01.00</span>
            </div>
        </div>
        
        <div class="content">
            <div class="status-banner {status_class}">
                <span class="status-icon">{'✅' if is_valid else '❌'}</span>
                <div>
                    <strong>Validation Status: {status_text}</strong>
                    {self._format_validation_summary(validation_result) if validation_result else ''}
                </div>
            </div>
            
            {self._format_summary_card(fields)}
            
            <section class="section">
                <h2 class="section-title">📊 CET1 Capital Components</h2>
                {self._format_fields_table(fields)}
            </section>
            
            <section class="section">
                <h2 class="section-title">📝 Audit Trail</h2>
                {self._format_audit_trail(audit_trail)}
            </section>
            
            {self._format_validation_issues(validation_result) if validation_result else ''}
        </div>
        
        <div class="footer">
            <p>Generated by COREP CA1 Reporting Assistant | Prototype Version</p>
            <p>This is a prototype output for demonstration purposes only.</p>
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def _format_summary_card(self, fields: Dict[str, Any]) -> str:
        """Format the summary card showing CET1 total."""
        cet1_total = fields.get("r0500_c0010", 0)
        return f"""
        <div class="summary">
            <div>Total Common Equity Tier 1 Capital</div>
            <div class="summary-value">£{cet1_total:,.0f}</div>
        </div>
        """
    
    def _format_fields_table(self, fields: Dict[str, Any]) -> str:
        """Format the fields table."""
        deduction_codes = ["r0350_c0010", "r0360_c0010", "r0370_c0010", 
                          "r0380_c0010", "r0390_c0010", "r0400_c0010"]
        total_codes = ["r0300_c0010", "r0500_c0010"]
        
        rows = []
        for field_code in sorted(self.fields.keys(), key=lambda x: self.fields[x].get("row_number", 999)):
            field_def = self.fields[field_code]
            value = fields.get(field_code, "")
            
            row_class = ""
            value_class = ""
            if field_code in deduction_codes:
                row_class = "row-deduction"
                if isinstance(value, (int, float)) and value < 0:
                    value_class = "value-negative"
            elif field_code in total_codes:
                row_class = "value-total"
            elif isinstance(value, (int, float)) and value > 0:
                value_class = "value-positive"
            
            value_display = f"£{value:,.0f}" if isinstance(value, (int, float)) else str(value)
            
            rows.append(f"""
            <tr class="{row_class}">
                <td>{field_def.get('row_number', '')}</td>
                <td><code>{field_code}</code></td>
                <td>{field_def.get('field_name', '')}</td>
                <td class="{value_class}">{value_display}</td>
            </tr>
            """)
        
        return f"""
        <table>
            <thead>
                <tr>
                    <th>Row</th>
                    <th>Field Code</th>
                    <th>Field Name</th>
                    <th>Value (£)</th>
                </tr>
            </thead>
            <tbody>
                {''.join(rows)}
            </tbody>
        </table>
        """
    
    def _format_audit_trail(self, audit_trail: List[Dict[str, Any]]) -> str:
        """Format the audit trail section."""
        if not audit_trail:
            return "<p>No audit trail items available.</p>"
        
        cards = []
        for item in audit_trail:
            confidence = item.get("confidence", "medium")
            confidence_class = f"confidence-{confidence}"
            
            cards.append(f"""
            <div class="audit-card">
                <div class="audit-header">
                    <span class="audit-field">{item.get('field_code', '')} - {item.get('field_name', '')}</span>
                    <span class="confidence-badge {confidence_class}">{confidence.upper()}</span>
                </div>
                <div><strong>Value:</strong> £{item.get('value', 0):,.0f}</div>
                <div><strong>Rationale:</strong> {item.get('rationale', 'N/A')}</div>
                <div class="citation">📚 {item.get('rule_citation', 'No citation')}</div>
            </div>
            """)
        
        return ''.join(cards)
    
    def _format_validation_summary(self, validation_result: Dict[str, Any]) -> str:
        """Format validation summary text."""
        errors = validation_result.get("errors", 0)
        warnings = validation_result.get("warnings", 0)
        return f"<br><small>{errors} error(s), {warnings} warning(s)</small>"
    
    def _format_validation_issues(self, validation_result: Dict[str, Any]) -> str:
        """Format validation issues section."""
        issues = validation_result.get("issues", [])
        if not issues:
            return ""
        
        rows = []
        for issue in issues:
            severity = issue.get("severity", "info")
            severity_icon = "❌" if severity == "error" else "⚠️" if severity == "warning" else "ℹ️"
            rows.append(f"""
            <tr>
                <td>{severity_icon} {severity.upper()}</td>
                <td><code>{issue.get('field', '')}</code></td>
                <td>{issue.get('message', '')}</td>
            </tr>
            """)
        
        return f"""
        <section class="section">
            <h2 class="section-title">⚠️ Validation Issues</h2>
            <table>
                <thead>
                    <tr>
                        <th>Severity</th>
                        <th>Field</th>
                        <th>Message</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        </section>
        """


def generate_html_report(
    corep_output: Dict[str, Any],
    validation_result: Dict[str, Any] = None,
    scenario: Dict[str, Any] = None
) -> str:
    """Convenience function to generate HTML report.
    
    Args:
        corep_output: COREP output dictionary
        validation_result: Optional validation result
        scenario: Optional scenario information
    
    Returns:
        HTML string
    """
    generator = ReportGenerator()
    return generator.generate_html_report(corep_output, validation_result, scenario)


def create_audit_log(corep_output: Dict[str, Any]) -> str:
    """Generate a markdown audit log document.
    
    Args:
        corep_output: COREP output dictionary
    
    Returns:
        Markdown string
    """
    audit_trail = corep_output.get("audit_trail", [])
    calculations = corep_output.get("calculations", [])
    
    lines = [
        "# COREP CA1 Audit Log",
        f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "\n## Field Calculations\n"
    ]
    
    for calc in calculations:
        lines.append(f"### {calc.get('field', 'Unknown')}")
        lines.append(f"- **Formula:** `{calc.get('formula', 'N/A')}`")
        lines.append(f"- **Result:** £{calc.get('result', 0):,.0f}")
        lines.append("")
    
    lines.append("\n## Audit Trail\n")
    
    for item in audit_trail:
        lines.append(f"### {item.get('field_code', '')} - {item.get('field_name', '')}")
        lines.append(f"- **Value:** £{item.get('value', 0):,.0f}")
        lines.append(f"- **Rule Citation:** {item.get('rule_citation', 'N/A')}")
        lines.append(f"- **Rationale:** {item.get('rationale', 'N/A')}")
        lines.append(f"- **Confidence:** {item.get('confidence', 'N/A')}")
        lines.append("")
    
    return "\n".join(lines)


if __name__ == "__main__":
    # Test report generation
    test_output = {
        "fields": {
            "r0010_c0010": 600000000,
            "r0020_c0010": 500000000,
            "r0030_c0010": 100000000,
            "r0130_c0010": 250000000,
            "r0200_c0010": 50000000,
            "r0300_c0010": 900000000,
            "r0350_c0010": -30000000,
            "r0500_c0010": 870000000
        },
        "audit_trail": [
            {
                "field_code": "r0350_c0010",
                "field_name": "Goodwill",
                "value": -30000000,
                "rule_citation": "CRR Article 36(1)(b)",
                "rationale": "Goodwill must be fully deducted from CET1",
                "confidence": "high"
            }
        ],
        "calculations": [
            {
                "field": "r0500_c0010",
                "formula": "r0300 + r0350",
                "result": 870000000
            }
        ]
    }
    
    validation = {
        "is_valid": True,
        "errors": 0,
        "warnings": 0,
        "issues": []
    }
    
    html = generate_html_report(test_output, validation)
    with open("test_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Generated test_report.html")
