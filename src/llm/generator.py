"""LLM generator for COREP CA1 output."""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from groq import Groq

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import GROQ_API_KEY, LLM_MODEL, LLM_TEMPERATURE

from .prompts import SYSTEM_PROMPT, get_calculation_prompt, get_validation_prompt


class COREPGenerator:
    """Generator for COREP CA1 structured output using LLM."""
    
    def __init__(self):
        """Initialize the generator with Groq client."""
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = LLM_MODEL
        self.temperature = LLM_TEMPERATURE
    
    def generate_corep_output(
        self,
        scenario: Dict[str, Any],
        question: str,
        retrieved_rules: List[Dict[str, Any]],
        regulatory_context: str = None
    ) -> Dict[str, Any]:
        """Generate COREP CA1 output for a scenario.
        
        Args:
            scenario: Scenario dictionary with inputs
            question: User's question
            retrieved_rules: List of retrieved regulatory chunks
            regulatory_context: Pre-formatted regulatory context (optional)
        
        Returns:
            Structured COREP output dictionary
        """
        # Format regulatory context if not provided
        if regulatory_context is None:
            regulatory_context = self._format_regulatory_context(retrieved_rules)
        
        # Generate the calculation prompt
        user_prompt = get_calculation_prompt(
            scenario=scenario,
            question=question,
            regulatory_context=regulatory_context
        )
        
        # Call the LLM
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            # Parse the response
            content = response.choices[0].message.content
            output = json.loads(content)
            
            # Add metadata
            output["_metadata"] = {
                "model": self.model,
                "retrieved_chunks": len(retrieved_rules),
                "scenario_id": scenario.get("scenario_id", "unknown")
            }
            
            return output
            
        except json.JSONDecodeError as e:
            return {
                "error": f"Failed to parse LLM response as JSON: {str(e)}",
                "raw_response": content if 'content' in locals() else None
            }
        except Exception as e:
            return {
                "error": f"LLM generation failed: {str(e)}"
            }
    
    def _format_regulatory_context(
        self, 
        chunks: List[Dict[str, Any]]
    ) -> str:
        """Format retrieved chunks for prompt."""
        if not chunks:
            return "No specific regulatory context available."
        
        parts = ["REGULATORY CONTEXT:", "=" * 50]
        
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"\n[{i}] {chunk.get('source', 'Unknown source')}")
            parts.append(f"Topic: {chunk.get('topic', 'General')}")
            parts.append("-" * 40)
            parts.append(chunk.get('text', ''))
            parts.append("")
        
        parts.append("=" * 50)
        return "\n".join(parts)
    
    def validate_output(
        self, 
        output: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate generated COREP output using LLM.
        
        Args:
            output: Generated COREP output to validate
        
        Returns:
            Validation result dictionary
        """
        prompt = get_validation_prompt(output)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a regulatory compliance validator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            return {
                "is_valid": False,
                "error": str(e)
            }


def process_scenario(
    scenario: Dict[str, Any],
    question: str,
    retriever: Any = None
) -> Dict[str, Any]:
    """Full pipeline to process a scenario and generate COREP output.
    
    Args:
        scenario: Scenario dictionary with inputs
        question: User's question
        retriever: Optional RegulatoryRetriever instance
    
    Returns:
        Complete COREP output with audit trail
    """
    # Import here to avoid circular imports
    from src.retrieval import get_retriever
    
    if retriever is None:
        retriever = get_retriever()
    
    # Retrieve relevant regulatory rules
    chunks = retriever.retrieve_for_scenario(scenario, question)
    regulatory_context = retriever.format_context_for_llm(chunks)
    
    # Generate COREP output
    generator = COREPGenerator()
    output = generator.generate_corep_output(
        scenario=scenario,
        question=question,
        retrieved_rules=chunks,
        regulatory_context=regulatory_context
    )
    
    # Add retrieval metadata
    if "error" not in output:
        output["_retrieval"] = {
            "chunks_retrieved": len(chunks),
            "citations": retriever.get_citations(chunks)
        }
    
    return output


if __name__ == "__main__":
    # Test the generator
    import json
    from pathlib import Path
    
    # Load a test scenario
    scenarios_path = Path(__file__).parent.parent.parent / "data" / "test_scenarios" / "scenarios.json"
    with open(scenarios_path, "r", encoding="utf-8") as f:
        scenarios_data = json.load(f)
    
    test_scenario = scenarios_data["scenarios"][0]  # Simple scenario
    
    print(f"Testing scenario: {test_scenario['title']}")
    print(f"Question: {test_scenario['user_question']}")
    print()
    
    # Process the scenario
    result = process_scenario(
        scenario=test_scenario,
        question=test_scenario["user_question"]
    )
    
    print("Generated Output:")
    print(json.dumps(result, indent=2))
