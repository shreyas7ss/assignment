"""Configuration settings for the COREP CA1 Reporting Assistant."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
REGULATORY_TEXTS_DIR = DATA_DIR / "regulatory_texts"
SCHEMAS_DIR = DATA_DIR / "schemas"
TEST_SCENARIOS_DIR = DATA_DIR / "test_scenarios"
VECTOR_DB_DIR = DATA_DIR / "vector_db"

# Create directories if they don't exist
for dir_path in [DATA_DIR, REGULATORY_TEXTS_DIR, SCHEMAS_DIR, TEST_SCENARIOS_DIR, VECTOR_DB_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model settings
EMBEDDING_MODEL = "text-embedding-3-small"  # Still using OpenAI for embeddings (or switch to local)
LLM_MODEL = "llama-3.3-70b-versatile"  # Groq's fast Llama model
LLM_TEMPERATURE = 0.1  # Low temperature for consistent regulatory output

# RAG settings
CHUNK_SIZE = 400  # Target chunk size in words
CHUNK_OVERLAP = 50  # Overlap between chunks
TOP_K_RETRIEVAL = 5  # Number of chunks to retrieve

# Template identifiers
TEMPLATE_CODE = "C_01.00"
TEMPLATE_NAME = "Own Funds"
SECTION_NAME = "Common Equity Tier 1"

# Currency
DEFAULT_CURRENCY = "GBP"
