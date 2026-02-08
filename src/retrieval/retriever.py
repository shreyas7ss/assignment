"""Retrieval module for fetching relevant regulatory rules."""

from typing import List, Dict, Any
from pathlib import Path

from .vector_db import RegulatoryVectorDB, initialize_vector_db

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import REGULATORY_TEXTS_DIR, TOP_K_RETRIEVAL


class RegulatoryRetriever:
    """Retriever for fetching relevant regulatory rules based on queries."""
    
    def __init__(self, vector_db: RegulatoryVectorDB = None):
        """Initialize the retriever.
        
        Args:
            vector_db: Optional pre-initialized vector database
        """
        if vector_db is None:
            chunks_file = REGULATORY_TEXTS_DIR / "pra_rulebook_chunks.json"
            self.db = initialize_vector_db(chunks_file)
        else:
            self.db = vector_db
    
    def retrieve_relevant_rules(
        self, 
        query: str, 
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant regulatory rules for a query.
        
        Args:
            query: Natural language query or scenario description
            top_k: Number of chunks to retrieve (default from config)
        
        Returns:
            List of relevant regulatory chunks with metadata
        """
        if top_k is None:
            top_k = TOP_K_RETRIEVAL
        
        results = self.db.search(query, top_k=top_k)
        return results
    
    def retrieve_for_scenario(
        self, 
        scenario: Dict[str, Any], 
        question: str,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """Retrieve rules relevant to a specific scenario and question.
        
        Args:
            scenario: Scenario dictionary with inputs and description
            question: User's question about the scenario
            top_k: Number of chunks to retrieve
        
        Returns:
            List of relevant regulatory chunks
        """
        # Build enhanced query from scenario context
        query_parts = [question]
        
        if "description" in scenario:
            query_parts.append(scenario["description"])
        
        # Add context based on inputs
        inputs = scenario.get("inputs", {})
        if inputs.get("goodwill", 0) > 0:
            query_parts.append("goodwill deduction intangible assets")
        if inputs.get("other_intangibles", 0) > 0:
            query_parts.append("intangible assets deduction")
        if inputs.get("deferred_tax_assets", 0) > 0:
            query_parts.append("deferred tax assets future profitability")
        if inputs.get("retained_earnings", 0) < 0:
            query_parts.append("losses retained earnings")
        
        # Combine query parts
        enhanced_query = " ".join(query_parts)
        
        return self.retrieve_relevant_rules(enhanced_query, top_k=top_k)
    
    def format_context_for_llm(
        self, 
        chunks: List[Dict[str, Any]]
    ) -> str:
        """Format retrieved chunks for inclusion in LLM prompt.
        
        Args:
            chunks: List of retrieved regulatory chunks
        
        Returns:
            Formatted string for prompt injection
        """
        if not chunks:
            return "No specific regulatory context retrieved."
        
        formatted_parts = []
        formatted_parts.append("REGULATORY CONTEXT:")
        formatted_parts.append("=" * 50)
        
        for i, chunk in enumerate(chunks, 1):
            formatted_parts.append(f"\n[{i}] {chunk['source']}")
            formatted_parts.append(f"Topic: {chunk['topic']}")
            formatted_parts.append(f"Relevance Score: {chunk['similarity_score']}")
            formatted_parts.append("-" * 40)
            formatted_parts.append(chunk['text'])
            formatted_parts.append("")
        
        formatted_parts.append("=" * 50)
        
        return "\n".join(formatted_parts)
    
    def get_citations(
        self, 
        chunks: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Extract citation information from retrieved chunks.
        
        Args:
            chunks: List of retrieved regulatory chunks
        
        Returns:
            List of citation dictionaries
        """
        citations = []
        for chunk in chunks:
            citations.append({
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "topic": chunk["topic"]
            })
        return citations


def get_retriever() -> RegulatoryRetriever:
    """Factory function to get a retriever instance."""
    return RegulatoryRetriever()


if __name__ == "__main__":
    # Test the retriever
    retriever = get_retriever()
    
    # Test simple query
    query = "How should goodwill be treated for CET1 capital?"
    print(f"Query: {query}\n")
    
    results = retriever.retrieve_relevant_rules(query, top_k=3)
    
    print("Retrieved chunks:")
    for result in results:
        print(f"  - {result['source']}: {result['topic']} (score: {result['similarity_score']})")
    
    # Test formatted output
    print("\n" + retriever.format_context_for_llm(results))
