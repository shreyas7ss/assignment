"""Vector database module for storing and retrieving regulatory text chunks."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import VECTOR_DB_DIR


class RegulatoryVectorDB:
    """Vector database for regulatory text storage and retrieval."""
    
    def __init__(self, collection_name: str = "regulatory_chunks"):
        """Initialize the vector database with ChromaDB.
        
        Args:
            collection_name: Name of the ChromaDB collection
        """
        self.collection_name = collection_name
        
        # Initialize ChromaDB with persistent storage
        self.client = chromadb.PersistentClient(
            path=str(VECTOR_DB_DIR),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Use sentence-transformers for embeddings (local, no API key needed)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"description": "PRA Rulebook and COREP regulatory text chunks"}
        )
    
    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        """Add regulatory text chunks to the vector database.
        
        Args:
            chunks: List of chunk dictionaries with keys:
                - chunk_id: Unique identifier
                - source: Source document reference
                - topic: Topic category
                - text: Full text content
                - keywords: List of keywords
        
        Returns:
            Number of chunks added
        """
        if not chunks:
            return 0
        
        ids = []
        documents = []
        metadatas = []
        
        for chunk in chunks:
            ids.append(chunk["chunk_id"])
            documents.append(chunk["text"])
            metadatas.append({
                "source": chunk["source"],
                "topic": chunk["topic"],
                "keywords": ", ".join(chunk.get("keywords", []))
            })
        
        # Upsert to handle duplicates
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        
        return len(chunks)
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant regulatory chunks.
        
        Args:
            query: Search query text
            top_k: Number of results to return
        
        Returns:
            List of matching chunks with similarity scores
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        chunks = []
        if results and results["ids"] and results["ids"][0]:
            for i, chunk_id in enumerate(results["ids"][0]):
                # Convert distance to similarity score (assuming L2 distance)
                distance = results["distances"][0][i] if results["distances"] else 0
                similarity = 1 / (1 + distance)  # Convert to 0-1 similarity
                
                chunks.append({
                    "chunk_id": chunk_id,
                    "text": results["documents"][0][i],
                    "source": results["metadatas"][0][i].get("source", ""),
                    "topic": results["metadatas"][0][i].get("topic", ""),
                    "keywords": results["metadatas"][0][i].get("keywords", ""),
                    "similarity_score": round(similarity, 4)
                })
        
        return chunks
    
    def get_chunk_count(self) -> int:
        """Get the total number of chunks in the database."""
        return self.collection.count()
    
    def clear_collection(self) -> None:
        """Clear all chunks from the collection."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn,
            metadata={"description": "PRA Rulebook and COREP regulatory text chunks"}
        )


def load_chunks_from_file(file_path: Path) -> List[Dict[str, Any]]:
    """Load regulatory chunks from a JSON file.
    
    Args:
        file_path: Path to the JSON file containing chunks
    
    Returns:
        List of chunk dictionaries
    """
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return data.get("chunks", [])


def initialize_vector_db(chunks_file: Optional[Path] = None) -> RegulatoryVectorDB:
    """Initialize the vector database and optionally load chunks.
    
    Args:
        chunks_file: Optional path to JSON file with chunks to load
    
    Returns:
        Initialized RegulatoryVectorDB instance
    """
    db = RegulatoryVectorDB()
    
    if chunks_file and chunks_file.exists():
        chunks = load_chunks_from_file(chunks_file)
        if chunks:
            count = db.add_chunks(chunks)
            print(f"Loaded {count} regulatory chunks into vector database")
    
    return db


if __name__ == "__main__":
    # Test the vector database
    from config import REGULATORY_TEXTS_DIR
    
    chunks_file = REGULATORY_TEXTS_DIR / "pra_rulebook_chunks.json"
    
    print("Initializing vector database...")
    db = initialize_vector_db(chunks_file)
    
    print(f"Total chunks in database: {db.get_chunk_count()}")
    
    # Test search
    test_query = "What items must be deducted from CET1 capital?"
    print(f"\nSearching for: '{test_query}'")
    results = db.search(test_query, top_k=3)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['source']} (score: {result['similarity_score']})")
        print(f"   Topic: {result['topic']}")
        print(f"   Text: {result['text'][:200]}...")
