from dotenv import load_dotenv
load_dotenv()

from retrieve import retrieve

from fastapi import FastAPI
from graph import graph

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Stripe docs RAG is running"}


@app.get("/ask")
def ask(question: str):
    out = graph.invoke({"question": question})
    return {
        "answer": out["answer"],
        "sources": [
            {"title": d["metadata"]["title"], "url": d["metadata"]["url"],
             "distance": round(d["distance"], 3)}
            for d in out["docs"]
        ],
    }

@app.get("/search")
def search(question: str, k: int = 5):
    return [
        {"title": d["metadata"]["title"], "url": d["metadata"]["url"],
         "content": d["content"]}
        for d in retrieve(question, k=k)
    ]
