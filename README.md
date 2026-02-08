# COREP CA1 Reporting Assistant

An LLM-assisted regulatory reporting tool for UK bank COREP submissions, focusing on Common Equity Tier 1 (CET1) capital calculations.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-green.svg)

## Overview

This prototype demonstrates how RAG (Retrieval-Augmented Generation) and LLMs can assist UK banks with regulatory reporting. The system:

- Takes natural language questions about reporting scenarios
- Retrieves relevant PRA Rulebook and CRR regulatory text
- Generates structured COREP CA1 template output
- Provides comprehensive audit trails with regulatory citations
- Validates output against business rules

## Scope

| Aspect | Details |
|--------|---------|
| **Template** | CA1 (C_01.00) - Own Funds |
| **Section** | Common Equity Tier 1 (rows 10-500) |
| **Fields** | 15 core CET1 fields |
| **Scenarios** | 7 test cases (simple to complex) |

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Streamlit UI  │────▶│   RAG System    │────▶│   LLM (GPT-4o)  │
│                 │     │   (ChromaDB)    │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                      │                        │
         ▼                      ▼                        ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Structured    │◀────│  Regulatory     │     │   Structured    │
│   Input Form    │     │  Text Chunks    │     │   JSON Output   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                                               │
         ▼                                               ▼
┌─────────────────┐                             ┌─────────────────┐
│   Validation    │◀────────────────────────────│   Audit Trail   │
│   Layer         │                             │                 │
└─────────────────┘                             └─────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│   Output Generation (Excel / HTML Report)   │
└─────────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.10 or higher
- OpenAI API key

### Setup

```bash
# Clone or navigate to project directory
cd corep-assistant

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure API key
copy .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

### Start the Application

```bash
streamlit run app.py
```

The application opens at `http://localhost:8501`

### Input Modes

1. **Structured Form** - Enter capital components directly
2. **Test Scenario** - Select from pre-defined scenarios
3. **Natural Language** - Describe your scenario in plain English

### Example Query

> "Our bank has £500m ordinary share capital, £100m share premium, £250m retained earnings, and £30m goodwill from an acquisition. Calculate our CET1 capital."

## Project Structure

```
corep-assistant/
├── app.py                          # Streamlit UI
├── config.py                       # Configuration settings
├── requirements.txt                # Dependencies
├── data/
│   ├── schemas/
│   │   └── ca1_schema.json         # CA1 template definition
│   ├── regulatory_texts/
│   │   └── pra_rulebook_chunks.json # Regulatory text for RAG
│   └── test_scenarios/
│       └── scenarios.json          # Test cases
├── src/
│   ├── retrieval/
│   │   ├── vector_db.py            # ChromaDB integration
│   │   └── retriever.py            # Document retrieval
│   ├── llm/
│   │   ├── prompts.py              # Prompt templates
│   │   └── generator.py            # LLM integration
│   ├── validation/
│   │   └── validator.py            # Validation rules
│   ├── output/
│   │   ├── excel_generator.py      # Excel output
│   │   └── report_generator.py     # HTML report
│   └── utils/
│       └── common.py               # Utility functions
└── tests/
    ├── test_retrieval.py
    ├── test_validation.py
    └── test_generation.py
```

## Test Scenarios

| ID | Title | Complexity | Description |
|----|-------|------------|-------------|
| S001 | Basic CET1 | Simple | No deductions |
| S002 | Share Premium | Simple | Focus on premiums |
| S003 | Goodwill Deduction | Medium | CRR Article 36(1)(b) |
| S004 | Intangible Assets | Medium | Other intangibles |
| S005 | Deferred Tax | Medium | DTA treatment |
| S006 | Multiple Deductions | Complex | Combined deductions |
| S007 | Negative Earnings | Complex | Loss scenarios |

## CET1 Fields Covered

**Capital Items:**
- `r0010` - Capital instruments eligible as CET1
- `r0020` - Paid up capital instruments
- `r0030` - Share premium
- `r0130` - Retained earnings
- `r0180` - Accumulated other comprehensive income
- `r0200` - Other reserves
- `r0220` - Funds for general banking risk

**Deductions:**
- `r0350` - Goodwill
- `r0360` - Other intangible assets
- `r0370` - Deferred tax assets

**Totals:**
- `r0300` - CET1 before adjustments
- `r0500` - CET1 capital (final)

## Validation Rules

| Rule | Description | Severity |
|------|-------------|----------|
| Required Fields | CET1 total and retained earnings required | Error |
| Deduction Signs | All deductions must be negative or zero | Error |
| Capital Positive | Capital instruments must be non-negative | Error |
| CET1 Total | Total must equal sum of components | Error |
| Capital Sum | Instruments = Paid up + Premium | Warning |

## Outputs

### Excel Template
- CA1 worksheet with styled fields
- Audit trail as separate sheet
- Validation results sheet

### HTML Report
- Modern responsive design
- CET1 summary card
- Field breakdown table
- Audit trail with confidence levels
- Validation status banner

## Limitations

- **Prototype scope**: Only covers CET1 section (not AT1/T2)
- **Simplified validation**: Basic rules implemented
- **Static regulatory text**: No live updates from PRA
- **No production integration**: Standalone demonstration

## Future Enhancements

1. Expand to full CA1 template (AT1, T2)
2. Add C02 (Capital Requirements) template
3. Real-time regulatory text updates
4. Integration with banking data warehouses
5. Multi-language support
6. PDF report generation

## Technical Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit 1.28+ |
| LLM | OpenAI GPT-4o |
| Embeddings | text-embedding-3-small |
| Vector DB | ChromaDB |
| Validation | Pydantic |
| Excel | openpyxl |

## License

This is a prototype for demonstration purposes only.

---

**Created for UK Bank COREP Reporting Assistance**
