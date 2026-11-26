from typing import TypedDict, List

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

from config import LLM_MODEL
from retrieve import retrieve

llm = ChatGoogleGenerativeAI(model=LLM_MODEL, max_output_tokens=2048,
                             thinking_level="minimal")

SYSTEM = (
    "You answer questions about Stripe payments, refunds and disputes. "
    "Use ONLY the provided context. If the context does not contain the "
    "answer, say you could not find it in the documentation. Be concise."
)


class State(TypedDict):
    question: str
    docs: List[dict]
    answer: str


def retrieve_node(state: State):
    return {"docs": retrieve(state["question"])}


def answer_node(state: State):
    context = "\n\n---\n\n".join(
        f"[{d['metadata']['title']}]\n{d['content']}" for d in state["docs"]
    )
    msgs = [
        SystemMessage(content=SYSTEM),
        HumanMessage(content=f"Context:\n{context}\n\nQuestion: {state['question']}"),
    ]
    return {"answer": llm.invoke(msgs).text}


_g = StateGraph(State)
_g.add_node("retrieve", retrieve_node)
_g.add_node("answer", answer_node)
_g.add_edge(START, "retrieve")
_g.add_edge("retrieve", "answer")
_g.add_edge("answer", END)
graph = _g.compile()
