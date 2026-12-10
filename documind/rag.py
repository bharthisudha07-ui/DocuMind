from . import config
from .ingestion import extract_text
from .chunking import chunk_pages
from .embeddings import embed_texts
from .vectorstore import VectorStore
from .llm import generate

NO_ANSWER = "I could not find this information in the uploaded documents."

PROMPT = """You are DocuMind, a document assistant.
Answer ONLY using the context below. If the answer is not in the context,
reply exactly: "{no_answer}"

Conversation so far:
{history}

Context:
{context}

Question: {question}
Answer:"""


class DocuMind:
    def __init__(self):
        self.store = None
        self.history = []  # list of (question, answer)

    def add_document(self, path):
        chunks = chunk_pages(extract_text(path))
        if not chunks:
            return 0
        vecs = embed_texts([c["text"] for c in chunks])
        if self.store is None:
            self.store = VectorStore(vecs.shape[1])
        self.store.add(vecs, chunks)
        return len(chunks)

    def ask(self, question, k=config.TOP_K):
        if self.store is None:
            return {"answer": "Please upload a document first.", "sources": []}
        hits = self.store.search(embed_texts([question])[0], k)
        context = "\n\n".join(
            f"[{h['source']} | page {h['page']}]\n{h['text']}" for h in hits)
        history = "\n".join(f"Q: {q}\nA: {a}" for q, a in self.history[-3:]) or "(none)"
        answer = generate(PROMPT.format(no_answer=NO_ANSWER, history=history,
                                        context=context, question=question))
        self.history.append((question, answer))
        sources = sorted({(h["source"], h["page"]) for h in hits})
        return {"answer": answer, "sources": sources}
