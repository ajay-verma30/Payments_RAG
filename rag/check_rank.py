from retrieve import _model, _col

TARGETS = ("disputes__how-disputes-work", "disputes__responding")
print("how-disputes-work chunks in db:",
      len(_col.get(where={"title": "disputes__how-disputes-work"})["ids"]))

q = _model.encode(["What happens when a dispute is lost?"]).tolist()
res = _col.query(query_embeddings=q, n_results=50,
                 include=["documents", "metadatas", "distances"])

for rank, (doc, m, dist) in enumerate(
        zip(res["documents"][0], res["metadatas"][0], res["distances"][0]), 1):
    if m["title"] in TARGETS:
        print(rank, round(dist, 3), m["title"], m["chunk_index"],
              doc[:150].replace("\n", " "))