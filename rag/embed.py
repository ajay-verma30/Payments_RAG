import json

import chromadb
from sentence_transformers import SentenceTransformer

from config import CHUNK_FILE, CHROMA_DIR, COLLECTION, EMBED_MODEL


def run():
    chunks = json.loads(CHUNK_FILE.read_text(encoding="utf-8"))
    model = SentenceTransformer(EMBED_MODEL)
    vectors = model.encode([c["content"] for c in chunks],
                           show_progress_bar=True, batch_size=32)

    client = chromadb.PersistentClient(path=CHROMA_DIR)
    try:
        client.delete_collection(COLLECTION)  # drop stale chunks from old runs
    except Exception:
        pass
    col = client.get_or_create_collection(
        name=COLLECTION, metadata={"hnsw:space": "cosine"}
    )

    # upsert in batches (chroma has a max batch size)
    B = 500
    for s in range(0, len(chunks), B):
        part = chunks[s:s + B]
        col.upsert(
            ids=[c["chunk_id"] for c in part],
            embeddings=vectors[s:s + B].tolist(),
            documents=[c["content"] for c in part],
            metadatas=[{"title": c["title"], "url": c["url"],
                        "chunk_index": c["chunk_index"]} for c in part],
        )
    print("Total vectors stored:", col.count())


if __name__ == "__main__":
    run()
