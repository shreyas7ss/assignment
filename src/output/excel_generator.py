"""Excel template generator for COREP CA1 output."""

import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, Fill, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCHEMAS_DIR


class ExcelGenerator:
    """Generator for COREP CA1 Excel template output."""
    
    def __init__(self, schema_path: Path = None):
        """Initialize the Excel generator.
        
        Args:
            schema_path: Path to CA1 schema JSON
        """
        if schema_path is None:
            schema_path = SCHEMAS_DIR / "ca1_schema.json"
        
        with open(schema_path, "r", encoding="utf-8") as f:
            self.schema = json.load(f)
        
        self.fields = {f["field_code"]: f for f in self.schema.get("fields", [])}
        
        # Styles
        self.header_font = Font(bold=True, color="FFFFFF")
        self.header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        self.cet1_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
        self.deduction_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
        self.total_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")
        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
    
    def generate_excel(
        self, 
        corep_output: Dict[str, Any],
        validation_result: Dict[str, Any] = None
    ) -> BytesIO:
        """Generate Excel file from COREP output.
        
        Args:
            corep_output: COREP output dictionary with fields
            validation_result: Optional validation result
        
        Returns:
            BytesIO object containing Excel file
        """
        wb = Workbook()
        
        # Main CA1 sheet
        ws_main = wb.active
        ws_main.title = "CA1 - Own Funds"
        self._create_ca1_sheet(ws_main, corep_output)
        
        # Audit trail sheet
        ws_audit = wb.create_sheet("Audit Trail")
        self._create_audit_sheet(ws_audit, corep_output)
        
        # Validation sheet (if provided)
        if validation_result:
            ws_val = wb.create_sheet("Validation")
            self._create_validation_sheet(ws_val, validation_result)
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output
    
    def _create_ca1_sheet(self, ws, corep_output: Dict[str, Any]) -> None:
        """Create the main CA1 template sheet."""
        fields = corep_output.get("fields", {})
        
        # Header
        ws.merge_cells('A1:D1')
        ws['A1'] = "COREP CA1 - Own Funds (Common Equity Tier 1)"
        ws['A1'].font = Font(bold=True, size=14)
        
        ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        ws['A3'] = f"Currency: {self.schema.get('currency', 'GBP')}"
        
        # Column headers
        headers = ["Row", "Field Code", "Field Name", "Value (£)"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=5, column=col, value=header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
            cell.alignment = Alignment(horizontal='center')
        
        # Field data
        row = 6
        deduction_codes = ["r0350_c0010", "r0360_c0010", "r0370_c0010", 
                          "r0380_c0010", "r0390_c0010", "r0400_c0010"]
        total_codes = ["r0300_c0010", "r0500_c0010"]
        
        for field_code in sorted(self.fields.keys(), key=lambda x: self.fields[x].get("row_number", 999)):
            field_def = self.fields[field_code]
            value = fields.get(field_code, "")
            
            ws.cell(row=row, column=1, value=field_def.get("row_number", ""))
            ws.cell(row=row, column=2, value=field_code)
            ws.cell(row=row, column=3, value=field_def.get("field_name", ""))
            
            # Format value
            value_cell = ws.cell(row=row, column=4)
            if isinstance(value, (int, float)):
                value_cell.value = value
                value_cell.number_format = '#,##0'
            else:
                value_cell.value = value
            
            # Apply styling based on field type
            for col in range(1, 5):
                cell = ws.cell(row=row, column=col)
                cell.border = self.border
                
                if field_code in deduction_codes:
                    cell.fill = self.deduction_fill
                elif field_code in total_codes:
                    cell.fill = self.total_fill
                else:
                    cell.fill = self.cet1_fill
            
            row += 1
        
        # Set column widths
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 50
        ws.column_dimensions['D'].width = 20
    
    def _create_audit_sheet(self, ws, corep_output: Dict[str, Any]) -> None:
        """Create the audit trail sheet."""
        audit_trail = corep_output.get("audit_trail", [])
        
        # Header
        ws.merge_cells('A1:F1')
        ws['A1'] = "Audit Trail"
        ws['A1'].font = Font(bold=True, size=12)
        
        # Column headers
        headers = ["Field Code", "Field Name", "Value", "Rule Citation", "Rationale", "Confidence"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.border = self.border
        
        # Audit data
        row = 4
        for item in audit_trail:
            ws.cell(row=row, column=1, value=item.get("field_code", ""))
            ws.cell(row=row, column=2, value=item.get("field_name", ""))
            
            value = item.get("value", "")
            value_cell = ws.cell(row=row, column=3)
            if isinstance(value, (int, float)):
                value_cell.value = value
                value_cell.number_format = '#,##0'
            else:
                value_cell.value = value
            
            ws.cell(row=row, column=4, value=item.get("rule_citation", ""))
            ws.cell(row=row, column=5, value=item.get("rationale", ""))
            ws.cell(row=row, column=6, value=item.get("confidence", ""))
            
            for col in range(1, 7):
                ws.cell(row=row, column=col).border = self.border
            
            row += 1
        
        # Set column widths
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 35
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 25
        ws.column_dimensions['E'].width = 50
        ws.column_dimensions['F'].width = 12
    
    def _create_validation_sheet(self, ws, validation_result: Dict[str, Any]) -> None:
        """Create the validation results sheet."""
        # Header
        ws['A1'] = "Validation Results"
        ws['A1'].font = Font(bold=True, size=12)
        
        # Summary
        ws['A3'] = "Status:"
        ws['B3'] = "PASSED" if validation_result.get("is_valid") else "FAILED"
        ws['B3'].font = Font(bold=True, color="00B050" if validation_result.get("is_valid") else "FF0000")
        
        ws['A4'] = f"Errors: {validation_result.get('errors', 0)}"
        ws['A5'] = f"Warnings: {validation_result.get('warnings', 0)}"
        
        # Issues table
        issues = validation_result.get("issues", [])
        if issues:
            headers = ["Severity", "Field", "Message"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=7, column=col, value=header)
                cell.font = self.header_font
                cell.fill = self.header_fill
                cell.border = self.border
            
            row = 8
            for issue in issues:
                ws.cell(row=row, column=1, value=issue.get("severity", ""))
                ws.cell(row=row, column=2, value=issue.get("field", ""))
                ws.cell(row=row, column=3, value=issue.get("message", ""))
                
                for col in range(1, 4):
                    cell = ws.cell(row=row, column=col)
                    cell.border = self.border
                    if issue.get("severity") == "error":
                        cell.fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
                    elif issue.get("severity") == "warning":
                        cell.fill = PatternFill(start_color="FFFFCC", end_color="FFFFCC", fill_type="solid")
                
                row += 1
        
        # Set column widths
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 60


def generate_excel_output(
    corep_output: Dict[str, Any],
    validation_result: Dict[str, Any] = None
) -> BytesIO:
    """Convenience function to generate Excel output.
    
    Args:
        corep_output: COREP output dictionary
        validation_result: Optional validation result
    
    Returns:
        BytesIO containing Excel file
    """
    generator = ExcelGenerator()
    return generator.generate_excel(corep_output, validation_result)


if __name__ == "__main__":
    # Test Excel generation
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
        ]
    }
    
    excel_output = generate_excel_output(test_output)
    with open("test_ca1_output.xlsx", "wb") as f:
        f.write(excel_output.read())
    print("Generated test_ca1_output.xlsx")
