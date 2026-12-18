# Custom RAG pipeline (no RetrievalQAChain): rewrite -> retrieve -> generate.

from app.services import llm, vector_store
from app.services.embeddings import embed_texts
from app.services.vector_store import RetrievedChunk

TOP_K = 4  # how many chunks to retrieve
MIN_SCORE = 0.10  # ignore chunks that barely match
MAX_HISTORY = 6  # recent messages used for follow-up questions

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the question using ONLY the context below. "
    "If the answer is not in the context, reply exactly: "
    "\"I don't know based on the provided documents.\" Keep the answer short."
)


def rewrite_query(question: str, history: list[dict[str, str]]) -> str:
    # Turn a follow-up like "what about its price?" into a standalone search query.
    if not history:
        return question

    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history[-MAX_HISTORY:])
    prompt = (
        "Rewrite the last user message as one standalone search query. "
        "Replace words like 'it' or 'that' using the conversation. "
        "Return only the query.\n\n"
        f"Conversation:\n{transcript}\n\nLast user message: {question}"
    )
    rewritten = llm.chat([{"role": "user", "content": prompt}], temperature=0)
    # A small model can ramble, so keep the original question if the result looks wrong.
    if not rewritten or len(rewritten) > 300:
        return question
    return rewritten


def retrieve(query: str) -> list[RetrievedChunk]:
    # Embed the query and return the closest chunks from Qdrant.
    vector = embed_texts([query])[0]
    chunks = vector_store.search(vector, TOP_K)
    return [chunk for chunk in chunks if chunk.score >= MIN_SCORE]


def answer(question: str, history: list[dict[str, str]]) -> tuple[str, list[RetrievedChunk]]:
    # Return the answer plus the chunks it was based on.
    chunks = retrieve(rewrite_query(question, history))
    if not chunks:
        return "I don't know based on the provided documents.", []

    context = "\n\n".join(f"[{i + 1}] {chunk.text}" for i, chunk in enumerate(chunks))
    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nContext:\n{context}"},
        *history[-MAX_HISTORY:],
        {"role": "user", "content": question},
    ]
    return llm.chat(messages), chunks