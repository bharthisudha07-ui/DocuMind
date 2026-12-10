import numpy as np
from documind.chunking import chunk_pages
from documind.vectorstore import VectorStore


def test_chunking_keeps_metadata():
    pages = [{"source": "a.pdf", "page": 3, "text": "word " * 1000}]
    chunks = chunk_pages(pages, chunk_size=200, overlap=20)
    assert len(chunks) > 1
    assert all(c["source"] == "a.pdf" and c["page"] == 3 for c in chunks)


def test_vectorstore_returns_nearest():
    vs = VectorStore(3)
    vs.add(np.array([[1, 0, 0], [0, 1, 0]], dtype="float32"),
           [{"text": "x", "source": "a", "page": 1},
            {"text": "y", "source": "b", "page": 2}])
    hit = vs.search(np.array([0, 1, 0], dtype="float32"), k=1)[0]
    assert hit["source"] == "b"
