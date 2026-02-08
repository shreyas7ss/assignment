# COREP CA1 Reporting Assistant - Summary Report

## Executive Summary

### Problem Statement
UK banks are required to submit COREP (Common Reporting) templates to the PRA, including the CA1 (Own Funds) template that reports capital adequacy metrics. This process involves:
- Interpreting complex CRR (Capital Requirements Regulation) rules
- Calculating CET1 capital with appropriate deductions
- Documenting regulatory justifications for each calculation
- Validating output against multiple business rules

Manual preparation is time-consuming, error-prone, and requires deep regulatory expertise.

### Solution Approach
We developed a prototype LLM-assisted reporting tool that:
1. **Accepts natural language queries** about capital reporting scenarios
2. **Retrieves relevant regulatory text** using RAG (Retrieval-Augmented Generation)
3. **Generates structured COREP output** with GPT-4o
4. **Provides audit trails** linking each field to regulatory citations
5. **Validates output** against business rules

### Key Results
| Metric | Target | Status |
|--------|--------|--------|
| Natural language input | ✅ | Implemented |
| Regulatory retrieval (RAG) | ✅ | 30 chunks indexed |
| Structured JSON output | ✅ | 15 fields covered |
| Audit trail generation | ✅ | Citations included |
| Validation rules | ✅ | 6 rules implemented |
| Test scenarios | ✅ | 7 scenarios created |

---

## Design & Implementation

### Architecture Choices

**Why RAG?**
- Regulatory text is domain-specific and frequently updated
- LLMs benefit from precise, retrieved context over parametric knowledge
- Enables citation of specific articles for audit compliance

**Why GPT-4o?**
- Excellent structured output capabilities (JSON mode)
- Strong reasoning for regulatory interpretation
- Fast response times for interactive use

**Why ChromaDB?**
- Lightweight, embedded vector database
- No external dependencies required
- Persistent storage for regulatory chunks

### Data Sources

| Source | Content | Chunks |
|--------|---------|--------|
| CRR Article 26 | CET1 capital items | 5 |
| CRR Article 28 | Capital instrument conditions | 3 |
| CRR Article 36 | Deductions from CET1 | 4 |
| CRR Article 37-38 | Intangibles & DTA treatment | 4 |
| EBA COREP Instructions | CA1 row-level guidance | 8 |
| Other CRR provisions | Supporting regulations | 6 |

**Total: 30 regulatory chunks**

### Key Technical Challenges

1. **Structured Output Consistency**
   - Challenge: LLM outputs varied in format
   - Solution: JSON mode with explicit schema instructions

2. **Deduction Sign Convention**
   - Challenge: Deductions must be negative values
   - Solution: Explicit validation rules + prompt instructions

3. **Cross-Field Validation**
   - Challenge: CET1 total must equal sum of components
   - Solution: Post-generation validation layer

---

## Results & Evaluation

### Test Scenario Performance

| Scenario | Complexity | Description |
|----------|------------|-------------|
| S001 | Simple | Basic CET1, no deductions |
| S002 | Simple | Focus on share premium |
| S003 | Medium | Goodwill deduction |
| S004 | Medium | Intangible assets |
| S005 | Medium | Deferred tax assets |
| S006 | Complex | Multiple deductions |
| S007 | Complex | Negative retained earnings |

### Example Output

**Scenario S003**: CET1 with goodwill deduction

Input:
- Ordinary share capital: £500,000,000
- Share premium: £100,000,000
- Retained earnings: £250,000,000
- Goodwill: £30,000,000

Generated Output:
```
r0010_c0010: £600,000,000 (Capital instruments)
r0130_c0010: £250,000,000 (Retained earnings)
r0300_c0010: £900,000,000 (CET1 before adjustments)
r0350_c0010: -£30,000,000 (Goodwill deduction)
r0500_c0010: £870,000,000 (CET1 total)
```

Audit Trail:
- **r0350_c0010**: Goodwill of £30m deducted per CRR Article 36(1)(b)
- Confidence: HIGH

### Validation Coverage

| Rule | Description | Type |
|------|-------------|------|
| Required fields | CET1 total present | Error |
| Deduction signs | Must be ≤ 0 | Error |
| Capital positive | Must be ≥ 0 | Error |
| CET1 total check | Sum verification | Error |
| Capital sum | Instruments = Paid up + Premium | Warning |

---

## Limitations & Next Steps

### Current Limitations

1. **Template Coverage**: Only CET1 section (not AT1, T2, or full CA1)
2. **Regulatory Updates**: Static text chunks, no live regulatory feed
3. **Validation Depth**: Basic rules, not full EBA validation ruleset
4. **Integration**: No connection to banking systems or data warehouses

### Known Issues

- Natural language parsing is simplified (structured input preferred)
- Some complex scenarios may require multiple iterations
- Confidence scoring is rule-based, not calibrated

### Production Roadmap

| Phase | Enhancement | Priority |
|-------|-------------|----------|
| 1 | Full CA1 template (AT1, T2) | High |
| 2 | C02 Capital Requirements | High |
| 3 | Live PRA/EBA regulatory feed | Medium |
| 4 | Banking system integration | Medium |
| 5 | Multi-template reporting | Low |

---

## Conclusion

This prototype demonstrates the feasibility of LLM-assisted regulatory reporting for COREP submissions. The RAG architecture provides:

- **Accuracy**: Retrieved regulatory context improves generation quality
- **Transparency**: Audit trails satisfy regulatory documentation requirements
- **Efficiency**: Structured output reduces manual data entry

With further development of template coverage and system integration, this approach could significantly reduce the burden of regulatory reporting for UK banks.

---

**Prepared by**: COREP Assistant Development Team  
**Date**: February 2024  
**Version**: Prototype 1.0
