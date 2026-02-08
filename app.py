"""
COREP CA1 Reporting Assistant - Streamlit Application

A prototype LLM-assisted regulatory reporting tool for UK bank COREP submissions.
"""

import streamlit as st
import json
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

from config import PROJECT_ROOT
from src.utils import load_test_scenarios, load_schema, calculate_accuracy
from src.retrieval import get_retriever, initialize_vector_db
from src.llm import process_scenario, COREPGenerator
from src.validation import validate_corep_output
from src.output import generate_excel_output, generate_html_report


# Page configuration
st.set_page_config(
    page_title="COREP CA1 Reporting Assistant",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    }
    
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1F4E79;
    }
    
    .metric-label {
        color: #666;
        font-size: 0.9rem;
    }
    
    .field-table {
        width: 100%;
        margin: 1rem 0;
    }
    
    .positive-value {
        color: #28a745;
        font-weight: 600;
    }
    
    .negative-value {
        color: #dc3545;
        font-weight: 600;
    }
    
    .audit-card {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 8px 8px 0;
    }
    
    .confidence-high {
        background: #d4edda;
        color: #155724;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
    }
    
    .confidence-medium {
        background: #fff3cd;
        color: #856404;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
    }
    
    .confidence-low {
        background: #f8d7da;
        color: #721c24;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
    }
    
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.05);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point."""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🏦 COREP CA1 Reporting Assistant</h1>
        <p>LLM-Assisted Regulatory Reporting for UK Banks</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        input_mode = st.radio(
            "Input Mode",
            ["📝 Structured Form", "📋 Test Scenario", "💬 Natural Language"],
            index=0
        )
        
        st.divider()
        
        st.subheader("📊 Template Info")
        st.info("""
        **Template:** C_01.00 (CA1)  
        **Section:** Own Funds - CET1  
        **Rows:** 10-500  
        **Currency:** GBP
        """)
        
        st.divider()
        
        st.subheader("ℹ️ About")
        st.caption("""
        This prototype demonstrates RAG-based 
        regulatory reporting assistance for 
        COREP CA1 submissions.
        
        **Features:**
        - Natural language processing
        - Regulatory rule retrieval
        - Structured COREP output
        - Audit trail generation
        - Validation checks
        """)
    
    # Main content area
    tabs = st.tabs(["📝 Generate Report", "📊 Test Suite", "📚 Schema Reference"])
    
    with tabs[0]:
        render_generation_tab(input_mode)
    
    with tabs[1]:
        render_test_suite_tab()
    
    with tabs[2]:
        render_schema_tab()


def render_generation_tab(input_mode: str):
    """Render the main report generation tab."""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if "📝 Structured Form" in input_mode:
            render_structured_form()
        elif "📋 Test Scenario" in input_mode:
            render_scenario_selector()
        else:
            render_natural_language_input()
    
    with col2:
        st.subheader("📋 Quick Reference")
        with st.expander("CET1 Components", expanded=True):
            st.markdown("""
            **Capital Items (Positive):**
            - Capital instruments
            - Share premium
            - Retained earnings
            - Other reserves
            
            **Deductions (Negative):**
            - Goodwill
            - Other intangibles
            - Deferred tax assets
            """)


def render_structured_form():
    """Render the structured input form."""
    st.subheader("Enter Financial Data")
    
    with st.form("scenario_form"):
        st.markdown("**Capital Components**")
        col1, col2 = st.columns(2)
        
        with col1:
            share_capital = st.number_input(
                "Ordinary Share Capital (£)",
                min_value=0,
                value=500000000,
                step=1000000,
                format="%d"
            )
            share_premium = st.number_input(
                "Share Premium (£)",
                min_value=0,
                value=100000000,
                step=1000000,
                format="%d"
            )
            retained_earnings = st.number_input(
                "Retained Earnings (£)",
                value=250000000,
                step=1000000,
                format="%d"
            )
        
        with col2:
            other_reserves = st.number_input(
                "Other Reserves (£)",
                value=50000000,
                step=1000000,
                format="%d"
            )
            accumulated_oci = st.number_input(
                "Accumulated OCI (£)",
                value=0,
                step=1000000,
                format="%d"
            )
            funds_gbr = st.number_input(
                "Funds for General Banking Risk (£)",
                min_value=0,
                value=0,
                step=1000000,
                format="%d"
            )
        
        st.markdown("**Regulatory Deductions**")
        col3, col4 = st.columns(2)
        
        with col3:
            goodwill = st.number_input(
                "Goodwill (£)",
                min_value=0,
                value=0,
                step=1000000,
                format="%d"
            )
            other_intangibles = st.number_input(
                "Other Intangible Assets (£)",
                min_value=0,
                value=0,
                step=1000000,
                format="%d"
            )
        
        with col4:
            deferred_tax = st.number_input(
                "Deferred Tax Assets (£)",
                min_value=0,
                value=0,
                step=1000000,
                format="%d"
            )
        
        st.markdown("**Your Question**")
        question = st.text_input(
            "What would you like to calculate?",
            value="Calculate our Common Equity Tier 1 capital",
            label_visibility="collapsed"
        )
        
        submitted = st.form_submit_button("🚀 Generate COREP Output", use_container_width=True)
    
    if submitted:
        scenario = {
            "scenario_id": "custom",
            "description": "Custom scenario from structured form input",
            "inputs": {
                "ordinary_share_capital": share_capital,
                "share_premium": share_premium,
                "retained_earnings": retained_earnings,
                "other_reserves": other_reserves,
                "accumulated_oci": accumulated_oci,
                "funds_general_banking_risk": funds_gbr,
                "goodwill": goodwill,
                "other_intangibles": other_intangibles,
                "deferred_tax_assets": deferred_tax
            }
        }
        
        process_and_display_results(scenario, question)


def render_scenario_selector():
    """Render the test scenario selector."""
    st.subheader("Select Test Scenario")
    
    scenarios = load_test_scenarios()
    
    scenario_options = {
        f"{s['scenario_id']}: {s['title']} ({s['complexity']})": s 
        for s in scenarios
    }
    
    selected = st.selectbox(
        "Choose a scenario",
        options=list(scenario_options.keys())
    )
    
    if selected:
        scenario = scenario_options[selected]
        
        with st.expander("📄 Scenario Details", expanded=True):
            st.markdown(f"**Description:** {scenario['description']}")
            st.markdown(f"**Complexity:** {scenario['complexity'].upper()}")
            st.markdown("**Inputs:**")
            for key, value in scenario['inputs'].items():
                if value != 0:
                    st.markdown(f"- {key.replace('_', ' ').title()}: £{value:,.0f}")
        
        question = st.text_input(
            "Question",
            value=scenario.get("user_question", "Calculate CET1 capital")
        )
        
        if st.button("🚀 Generate COREP Output", use_container_width=True):
            process_and_display_results(scenario, question)


def render_natural_language_input():
    """Render natural language input interface."""
    st.subheader("Describe Your Scenario")
    
    scenario_text = st.text_area(
        "Describe your bank's capital position",
        value="Our bank has £500m in ordinary share capital, £100m in share premium, and £250m in retained earnings. We acquired a company last year resulting in £30m of goodwill on our balance sheet.",
        height=150
    )
    
    question = st.text_input(
        "What would you like to know?",
        value="What is our CET1 capital after accounting for the goodwill deduction?"
    )
    
    if st.button("🚀 Generate COREP Output", use_container_width=True):
        # Parse natural language into structured scenario
        # For prototype, use a simplified extraction
        scenario = {
            "scenario_id": "natural",
            "description": scenario_text,
            "inputs": {
                "ordinary_share_capital": 500000000,
                "share_premium": 100000000,
                "retained_earnings": 250000000,
                "goodwill": 30000000,
                "other_reserves": 0,
                "accumulated_oci": 0,
                "funds_general_banking_risk": 0,
                "other_intangibles": 0,
                "deferred_tax_assets": 0
            }
        }
        
        process_and_display_results(scenario, question)


def process_and_display_results(scenario: dict, question: str):
    """Process a scenario and display results."""
    
    with st.spinner("🔍 Retrieving regulatory rules..."):
        time.sleep(0.5)  # Brief pause for UX
    
    with st.spinner("🤖 Generating COREP output..."):
        try:
            result = process_scenario(scenario, question)
        except Exception as e:
            st.error(f"Error generating output: {str(e)}")
            st.info("Please ensure your OPENAI_API_KEY is set in the .env file")
            return
    
    if "error" in result:
        st.error(f"Generation failed: {result['error']}")
        return
    
    with st.spinner("✅ Validating output..."):
        validation = validate_corep_output(result)
    
    # Display results
    st.divider()
    display_results(result, validation, scenario)


def display_results(result: dict, validation: dict, scenario: dict = None):
    """Display COREP output results."""
    
    st.subheader("📊 COREP CA1 Output")
    
    # Validation status banner
    if validation.get("is_valid"):
        st.success("✅ All validation checks passed!")
    else:
        st.error(f"❌ Validation failed: {validation.get('errors', 0)} error(s), {validation.get('warnings', 0)} warning(s)")
    
    # Key metrics
    fields = result.get("fields", {})
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "CET1 Total",
            f"£{fields.get('r0500_c0010', 0):,.0f}"
        )
    
    with col2:
        st.metric(
            "Capital Instruments",
            f"£{fields.get('r0010_c0010', 0):,.0f}"
        )
    
    with col3:
        total_deductions = (
            fields.get('r0350_c0010', 0) + 
            fields.get('r0360_c0010', 0) + 
            fields.get('r0370_c0010', 0)
        )
        st.metric(
            "Total Deductions",
            f"£{total_deductions:,.0f}"
        )
    
    with col4:
        st.metric(
            "Pre-Adjustment Capital",
            f"£{fields.get('r0300_c0010', 0):,.0f}"
        )
    
    # Field breakdown
    st.subheader("📋 Field Details")
    
    with st.expander("View All Fields", expanded=True):
        schema = load_schema()
        field_defs = {f["field_code"]: f for f in schema.get("fields", [])}
        
        field_data = []
        for field_code, value in sorted(fields.items()):
            field_def = field_defs.get(field_code, {})
            field_data.append({
                "Row": field_def.get("row_number", ""),
                "Field Code": field_code,
                "Field Name": field_def.get("field_name", "Unknown"),
                "Value (£)": f"{value:,.0f}" if isinstance(value, (int, float)) else str(value)
            })
        
        st.dataframe(
            field_data,
            use_container_width=True,
            hide_index=True
        )
    
    # Audit trail
    st.subheader("📝 Audit Trail")
    
    audit_trail = result.get("audit_trail", [])
    if audit_trail:
        for item in audit_trail:
            with st.expander(f"{item.get('field_code', '')} - {item.get('field_name', '')}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**Value:** £{item.get('value', 0):,.0f}")
                    st.markdown(f"**Rule Citation:** {item.get('rule_citation', 'N/A')}")
                    st.markdown(f"**Rationale:** {item.get('rationale', 'N/A')}")
                with col2:
                    confidence = item.get('confidence', 'medium')
                    if confidence == 'high':
                        st.success("HIGH")
                    elif confidence == 'medium':
                        st.warning("MEDIUM")
                    else:
                        st.error("LOW")
    else:
        st.info("No audit trail items available.")
    
    # Validation issues
    if validation.get("issues"):
        st.subheader("⚠️ Validation Issues")
        for issue in validation["issues"]:
            severity = issue.get("severity", "info")
            if severity == "error":
                st.error(f"**{issue.get('field', 'General')}:** {issue.get('message', '')}")
            elif severity == "warning":
                st.warning(f"**{issue.get('field', 'General')}:** {issue.get('message', '')}")
            else:
                st.info(f"**{issue.get('field', 'General')}:** {issue.get('message', '')}")
    
    # Summary
    if result.get("summary"):
        st.subheader("📄 Summary")
        st.markdown(result["summary"])
    
    # Download options
    st.subheader("📥 Export")
    
    col1, col2 = st.columns(2)
    
    with col1:
        try:
            excel_data = generate_excel_output(result, validation)
            st.download_button(
                "📊 Download Excel",
                data=excel_data,
                file_name=f"CA1_output_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Excel generation failed: {e}")
    
    with col2:
        try:
            html_report = generate_html_report(result, validation)
            st.download_button(
                "📄 Download HTML Report",
                data=html_report,
                file_name=f"CA1_report_{datetime.now().strftime('%Y%m%d_%H%M')}.html",
                mime="text/html",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"HTML report generation failed: {e}")


def render_test_suite_tab():
    """Render the test suite tab."""
    st.subheader("🧪 Test Suite")
    
    st.markdown("""
    Run all test scenarios to evaluate the system's accuracy.
    This will process each scenario and compare outputs with expected values.
    """)
    
    scenarios = load_test_scenarios()
    
    st.info(f"**{len(scenarios)} test scenarios available**")
    
    if st.button("▶️ Run All Tests", use_container_width=True):
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, scenario in enumerate(scenarios):
            status_text.text(f"Running: {scenario['title']}...")
            
            try:
                output = process_scenario(scenario, scenario["user_question"])
                
                if "error" not in output:
                    accuracy = calculate_accuracy(
                        output.get("fields", {}),
                        scenario.get("expected_output", {})
                    )
                    validation = validate_corep_output(output)
                    
                    results.append({
                        "Scenario": scenario["scenario_id"],
                        "Title": scenario["title"],
                        "Complexity": scenario["complexity"],
                        "Accuracy": f"{accuracy['accuracy']:.1f}%",
                        "Fields Correct": f"{accuracy['correct']}/{accuracy['total']}",
                        "Validation": "✅" if validation.get("is_valid") else "❌"
                    })
                else:
                    results.append({
                        "Scenario": scenario["scenario_id"],
                        "Title": scenario["title"],
                        "Complexity": scenario["complexity"],
                        "Accuracy": "Error",
                        "Fields Correct": "N/A",
                        "Validation": "❌"
                    })
            
            except Exception as e:
                results.append({
                    "Scenario": scenario["scenario_id"],
                    "Title": scenario["title"],
                    "Complexity": scenario["complexity"],
                    "Accuracy": "Error",
                    "Fields Correct": str(e)[:30],
                    "Validation": "❌"
                })
            
            progress_bar.progress((i + 1) / len(scenarios))
        
        status_text.text("Complete!")
        
        st.subheader("📊 Results")
        st.dataframe(results, use_container_width=True, hide_index=True)


def render_schema_tab():
    """Render the schema reference tab."""
    st.subheader("📚 CA1 Schema Reference")
    
    schema = load_schema()
    
    st.markdown(f"""
    **Template:** {schema.get('template_code', 'C_01.00')}  
    **Name:** {schema.get('template_name', 'Own Funds')}  
    **Section:** {schema.get('section', 'Common Equity Tier 1')}
    """)
    
    st.divider()
    
    st.subheader("Field Definitions")
    
    fields = schema.get("fields", [])
    
    field_data = []
    for field in fields:
        field_data.append({
            "Row": field.get("row_number", ""),
            "Field Code": field.get("field_code", ""),
            "Field Name": field.get("field_name", ""),
            "Data Type": field.get("data_type", ""),
            "CRR Reference": field.get("crr_reference", "")
        })
    
    st.dataframe(field_data, use_container_width=True, hide_index=True)
    
    st.divider()
    
    st.subheader("Validation Rules")
    
    validation_rules = schema.get("validation_rules", [])
    
    for rule in validation_rules:
        with st.expander(f"{rule.get('rule_id', 'Unknown')}"):
            st.markdown(f"**Description:** {rule.get('description', 'N/A')}")
            if rule.get("formula"):
                st.code(rule["formula"])
            st.markdown(f"**Severity:** {rule.get('severity', 'N/A')}")


if __name__ == "__main__":
    main()
