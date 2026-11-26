from pathlib import Path

BASE = Path(__file__).parent

# Data folders (same layout as the notebooks)
RAW_DIR = BASE / "raw"
RAW_DOCS_DIR = RAW_DIR / "raw_docs"
CLEANED_DIR = BASE / "cleaned"
CHUNK_FILE = BASE / "chunked" / "chunks.json"
EMBEDDING_FILE = BASE / "embeddings" / "chunks_with_embeddings.json"

# Vector store (must match what the embeddings notebook created)
CHROMA_DIR = str(BASE / "chroma_db")
COLLECTION = "stripe_docs"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Extraction
LLMS_URL = "https://docs.stripe.com/llms.txt"
KEYWORDS = ["payment", "payments", "refund", "refunds", "dispute", "disputes"]
MIN_WORDS = 150

# Chunking
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Chatbot
LLM_MODEL = "gemini-3.1-flash-lite"
TOP_K = 6
CANDIDATES = 40
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Core docs that llms.txt does not list (added manually)
EXTRA_URLS = [
    "https://docs.stripe.com/disputes.md",
    "https://docs.stripe.com/disputes/how-disputes-work.md",
    "https://docs.stripe.com/disputes/responding.md",
    "https://docs.stripe.com/disputes/categories.md",
    "https://docs.stripe.com/disputes/reason-codes-defense-requirements.md",
    "https://docs.stripe.com/disputes/withdrawing.md",
    "https://docs.stripe.com/disputes/smart-disputes.md",
]
