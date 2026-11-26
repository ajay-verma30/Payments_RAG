import chromadb
from sentence_transformers import SentenceTransformer, CrossEncoder

from config import (CHROMA_DIR, COLLECTION, EMBED_MODEL, TOP_K,
                    CANDIDATES, RERANK_MODEL)

_model = SentenceTransformer(EMBED_MODEL)
_reranker = CrossEncoder(RERANK_MODEL)
_col = chromadb.PersistentClient(path=CHROMA_DIR).get_collection(COLLECTION)


def retrieve(question: str, k: int = TOP_K, candidates: int = CANDIDATES):
    q = _model.encode([question]).tolist()
    res = _col.query(query_embeddings=q, n_results=candidates,
                     include=["documents", "metadatas", "distances"])
    items = [
        {"content": d, "metadata": m, "distance": dist}
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0],
                              res["distances"][0])
    ]

    pairs = [
        (question, it["metadata"]["title"].replace("__", " ").replace("-", " ")
         + "\n" + it["content"])
        for it in items
    ]
    for it, s in zip(items, _reranker.predict(pairs)):
        it["score"] = float(s)

    items.sort(key=lambda x: x["score"], reverse=True)
    return items[:k]


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "What happens when a dispute is lost?"
    for r in retrieve(q):
        print(round(r["score"], 2), r["metadata"]["title"], r["metadata"]["chunk_index"])
        print(r["content"][:200].replace("\n", " "), "\n")