import json

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CLEANED_DIR, CHUNK_FILE, CHUNK_SIZE, CHUNK_OVERLAP


def run():
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n## ", "\n###", "\n\n", "\n", " ", ""],
    )

    all_chunks = []
    for f in CLEANED_DIR.glob("*.json"):
        doc = json.loads(f.read_text(encoding="utf-8"))
        for i, text in enumerate(splitter.split_text(doc["content"])):
            all_chunks.append({
                "chunk_id": f"{f.stem}_{i}",
                "title": doc["title"],
                "url": doc["url"],
                "chunk_index": i,
                "content": text,
            })

    CHUNK_FILE.parent.mkdir(parents=True, exist_ok=True)
    CHUNK_FILE.write_text(
        json.dumps(all_chunks, indent=4, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved {len(all_chunks)} chunks to {CHUNK_FILE}")


if __name__ == "__main__":
    run()
