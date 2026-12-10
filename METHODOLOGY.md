# DocuMind – Enterprise Retrieval-Augmented Document Intelligence Assistant

## Methodology Document

> **Status legend:** ✅ Implemented in this repository · 🟡 Skeleton / partially implemented · 🔜 Planned.
> No performance results are reported here because no formal evaluation has been run yet.

---

## 1. Introduction

DocuMind is an AI-powered document intelligence assistant that answers natural-language questions from uploaded **PDF** and **Word** documents using **Retrieval-Augmented Generation (RAG)**. Instead of asking a language model to answer from memory, DocuMind first *retrieves* the most relevant passages from the user's own documents and then asks the model to answer *only* from those passages, with citations (document name and page number).

**Why it matters:** Organizations hold huge document collections (contracts, policies, research, reports). Finding one fact by hand is slow and error-prone.

**Applications:** legal contracts and case files, research papers, internal policies, technical documentation, healthcare reports, customer-support records.

## 2. Problem Statement

A mid-sized law firm with 200 attorneys manages more than 500,000 pages of legal documents. Staff spend roughly 40% of billable time manually searching for information. Keyword search misses synonyms and context, and reading full documents does not scale.

**How DocuMind helps:** it converts documents into searchable semantic vectors, retrieves relevant passages in seconds, and generates a grounded, cited answer – reducing manual search effort. *(The size of the time saving is a goal, not a measured result.)*

## 3. Project Objectives

| # | Objective | Expected outcome |
|---|-----------|------------------|
| 1 | Ingest PDF and Word files | Text extracted with page references |
| 2 | Enable semantic search | Relevant passages found even without exact keywords |
| 3 | Generate grounded answers | Answers restricted to document context |
| 4 | Provide citations | Document name + page shown with every answer |
| 5 | Support multi-turn chat | Follow-up questions understood |
| 6 | Deploy reliably | Dockerized app on AWS EC2, S3 storage |
| 7 | Protect privacy | Optional fully local/offline LLM |

## 4. Existing System

| Method | Limitation |
|--------|-----------|
| Manual reading | Very slow; does not scale to 500,000 pages |
| Ctrl+F / keyword search | Misses synonyms and paraphrases; no understanding |
| File-server folder search | Searches names/metadata, not meaning |
| Generic chatbots (no RAG) | May hallucinate; no access to private documents; no citations |

## 5. Proposed System

A RAG pipeline: documents → text → chunks → embeddings → vector index. At question time, the question is embedded, the nearest chunks are retrieved, and an LLM writes an answer using only those chunks. Sources are shown with the answer.

**Why RAG instead of fine-tuning?** Documents change often; RAG needs no retraining, keeps data private, and makes citations possible.

## 6. System Architecture

```mermaid
flowchart TD
    U[User - Streamlit UI] -->|Upload PDF/DOCX| UP[Document Upload Module]
    UP -->|store original| S3[(AWS S3 - planned)]
    UP --> EX[Text Extraction<br/>PyMuPDF / python-docx]
    EX --> CH[Text Chunking<br/>RecursiveCharacterTextSplitter]
    CH --> EM[Embedding Generation<br/>all-MiniLM-L6-v2]
    EM --> VS[(FAISS Vector Index + Metadata)]
    U -->|Question| QP[Query Processing + Memory]
    QP --> QE[Query Embedding]
    QE --> SS[Semantic Search Top-K]
    VS --> SS
    SS --> PR[Prompt Builder<br/>context + history + rules]
    PR --> LLM[LLM: Ollama or Gemini]
    LLM --> CT[Citation Module]
    CT --> U
```

| Stage | Description |
|-------|-------------|
| Document Upload | User uploads files through the UI |
| Document Processing | File type detected, routed to the right extractor |
| Text Extraction | Text read page by page |
| Text Chunking | Pages split into overlapping chunks |
| Embedding Generation | Each chunk becomes a 384-dimension vector |
| Vector Storage | Vectors + metadata saved in FAISS |
| Semantic Search | Question vector compared to chunk vectors |
| LLM Generation | Model answers from retrieved context only |
| Source Citation | Document name and page appended |

## 7. Methodology / Implementation Workflow

```mermaid
flowchart LR
    A[1 Ingest] --> B[2 Extract] --> C[3 Chunk] --> D[4 Embed] --> E[5 Store]
    F[6 Query] --> G[7 Retrieve] --> H[8 Generate] --> I[9 Cite] --> J[10 Memory]
    E --> G
```

### Step 1: Document Ingestion ✅
Users upload `.pdf` or `.docx` files in the sidebar. Files are written to a temporary location and passed to the extraction module. (S3 storage of originals is 🔜 planned.)

### Step 2: Text Extraction ✅
**PyMuPDF** is used for PDFs because it is fast and gives page-level text. **python-docx** reads Word files. Word has no fixed pages, so paragraphs are grouped into *pseudo-pages* (40 paragraphs each) – page numbers for `.docx` are therefore approximate.

```python
with fitz.open(path) as doc:
    for i, page in enumerate(doc, start=1):
        text = page.get_text().strip()
```

> Scanned PDFs (images) need OCR, which is 🔜 planned.

### Step 3: Text Chunking ✅
`RecursiveCharacterTextSplitter` splits text on paragraphs, then sentences, then words. Defaults: **800 characters** with **120 overlap**, so ideas are not cut in half. Every chunk keeps its `source` and `page`.

### Step 4: Embedding Generation ✅
`sentence-transformers/all-MiniLM-L6-v2` converts each chunk to a 384-dimension vector. It is small, fast on CPU, and runs locally. Vectors are normalized so inner product equals cosine similarity.

### Step 5: Vector Database ✅
**FAISS** (`IndexFlatIP`) stores vectors in memory; a parallel list holds metadata. FAISS was chosen for simplicity and speed; **Qdrant** is a better choice for persistence and scale (🔜).

### Step 6: Query Processing ✅
The user's question is embedded with the same model.

### Step 7: Information Retrieval ✅
The index returns the **Top-K (default 4)** most similar chunks with similarity scores.

### Step 8: LLM Integration ✅
A prompt combines rules, recent history, retrieved context, and the question. The model is told to answer *only* from context and otherwise reply that the information was not found. Providers: **Ollama** (local) or **Gemini** (API).

### Step 9: Source Citation ✅
Retrieved chunks carry document name and page. The UI shows them under the answer, e.g. `contract.pdf (p. 12)`.

> Note: citations list the *retrieved* pages. They show where the model looked, not a proof that every sentence is supported. Sentence-level attribution is 🔜 planned.

### Step 10: Conversational Memory ✅
The last 3 question–answer pairs are included in the prompt. Retrieval currently uses only the latest question, so very short follow-ups ("what about section 5?") may retrieve poorly; question rewriting is 🔜 planned.

## 8. Technology Stack

| Technology | Purpose | Implementation Details |
|-----------|---------|------------------------|
| Python 3.11 | Main language | Entire pipeline |
| Custom RAG pipeline | Orchestration | `documind/rag.py` (simple, transparent, no framework lock-in) |
| PyMuPDF | PDF extraction | Page-wise text |
| python-docx | Word extraction | Paragraph grouping |
| RecursiveCharacterTextSplitter | Chunking | 800 / 120 |
| Sentence Transformers | Embeddings | all-MiniLM-L6-v2, 384-d |
| FAISS | Vector search | `IndexFlatIP`, cosine via normalization |
| Ollama / Gemini | Answer generation | Selected by `LLM_PROVIDER` |
| Streamlit | Frontend | Upload + chat UI |
| Docker | Packaging | `Dockerfile` ✅ |
| AWS EC2 | Hosting | 🔜 planned |
| AWS S3 | Document storage | 🔜 planned |
| AWS Lambda | Async processing | 🟡 skeleton in `lambda/handler.py` |
| pytest | Testing | `tests/` |

## 9. Module Description

| Module | File | Responsibility |
|--------|------|----------------|
| Document Upload | `app.py` | Accept files, show indexing status |
| Text Extraction | `documind/ingestion.py` | PDF/DOCX to page-tagged text |
| Text Chunking | `documind/chunking.py` | Overlapping chunks with metadata |
| Embedding | `documind/embeddings.py` | Load model once, encode text |
| Vector Search | `documind/vectorstore.py` | Add vectors, Top-K search |
| LLM Integration | `documind/llm.py` | Call Ollama or Gemini |
| Pipeline/Memory | `documind/rag.py` | Orchestrate steps, history, prompt |
| Chat Interface | `app.py` | Chat messages and history |
| Citation | `documind/rag.py` + `app.py` | Collect and display source/page |

## 10. Database and Data Management

| Data | Where (current) | Where (planned for production) |
|------|-----------------|--------------------------------|
| Original files | Temporary local file | AWS S3 (encrypted bucket) |
| Vectors | FAISS in memory | Persisted FAISS file or Qdrant |
| Metadata | Python list (`source`, `page`, `text`) | Qdrant payload / database |
| Chat history | Streamlit session | Per-user database |

Retrieval flow: query vector → nearest vectors → metadata lookup → text + citation.
Currently the index is rebuilt each session; persistence is 🔜 planned.

## 11. User Interface

Built with **Streamlit** (chosen for fast Python-only development):
- **Sidebar:** multi-file upload with indexing progress.
- **Main area:** chat input and message history.
- **Answers:** shown with a **Sources** line (document + page).

## 12. Performance Evaluation

**Targets (goals, not achieved results):**

| Metric | Target | Status |
|--------|--------|--------|
| Response latency | < 5 seconds | Not yet measured |
| Retrieval accuracy | > 90% | Not yet measured |
| Answer scope | Only from document context | Enforced by prompt; not yet validated |

**Planned evaluation method**
- **Retrieval accuracy / Precision@K:** fraction of retrieved chunks that are relevant.
- **Recall@K:** fraction of all relevant chunks that were retrieved.
- **Response latency:** end-to-end time per question (median and p95).
- **Hallucination prevention:** test questions whose answers are *not* in the documents; the system should answer "not found".

```python
def precision_at_k(retrieved_ids, relevant_ids, k):
    top = retrieved_ids[:k]
    return len([i for i in top if i in relevant_ids]) / k

def recall_at_k(retrieved_ids, relevant_ids, k):
    top = retrieved_ids[:k]
    return len([i for i in top if i in relevant_ids]) / max(len(relevant_ids), 1)
```

A labeled test set (question → expected document/page) must be built before any numbers are reported.

## 13. Security and Privacy

| Area | Approach |
|------|----------|
| Document privacy | Embeddings and search run locally; only the retrieved context goes to the LLM |
| Local processing | Sentence Transformers + FAISS need no external service |
| Offline option | Use **Ollama** so no data leaves the machine |
| Access control | 🔜 Planned: login, per-user/per-matter document isolation |
| Cloud | 🔜 Planned: S3 encryption, IAM least privilege, HTTPS |
| Secrets | API keys in environment variables (`.env`, never committed) |

Using the Gemini API sends retrieved text to an external service; confidential legal/medical data should use the local option unless policy allows otherwise.

## 14. Testing

| Type | Scope | Status |
|------|-------|--------|
| Unit | Chunking keeps metadata; vector store returns nearest chunk | ✅ `tests/test_core.py` |
| Integration | Upload → index → ask → cited answer | 🔜 |
| Retrieval testing | Labeled question set, Precision/Recall@K | 🔜 |
| Response validation | Out-of-scope questions return "not found" | 🔜 |

Run tests: `pytest -q`

## 15. Deployment

**Docker (✅ Dockerfile provided)**
```bash
docker build -t documind .
docker run -p 8501:8501 --env-file .env documind
```

**AWS (🔜 planned)**
1. **EC2:** run the container; open port 8501 (or place behind a load balancer with HTTPS).
2. **S3:** store uploaded originals in a private, encrypted bucket.
3. **Lambda:** S3 upload event triggers asynchronous ingestion (skeleton in `lambda/handler.py`).

```mermaid
flowchart LR
    User --> EC2[EC2 - Docker: Streamlit + RAG]
    EC2 --> S3[(S3 Bucket)]
    S3 -->|upload event| L[Lambda - async ingestion]
    L --> S3
```

Note: a large local Ollama model needs a suitably sized instance (RAM/GPU).

## 16. Future Enhancements

| Enhancement | Benefit |
|-------------|---------|
| Hybrid Search (BM25 + vectors) | Better exact-term matching (clause numbers, names) |
| Semantic Chunking | Chunks follow meaning, not length |
| Advanced Embeddings | Higher retrieval quality |
| Reranking (cross-encoder) | More precise Top-K |
| Agentic RAG | Model decides when/how to search |
| Voice interaction | Speech in/out |
| Fully offline LLM | Maximum privacy |
| Multi-agent workflow | Specialist agents (search, summarize, verify) |
| OCR, persistence, auth | Production readiness |

## 17. Applications

| Domain | Example use |
|--------|-------------|
| Legal | Find clauses across contracts and case files |
| Healthcare | Query reports and guidelines (with strict privacy controls) |
| Education | Ask questions about papers and course material |
| Enterprise | HR/IT policy lookup, support knowledge base |
| Government | Search regulations and public records |

## 18. Conclusion

DocuMind demonstrates a practical, transparent RAG architecture that makes large document collections searchable by meaning and answerable with cited sources. The current repository implements the core pipeline (extraction, chunking, embeddings, FAISS search, LLM answers, citations, memory, Streamlit UI, Docker packaging). Cloud deployment, persistence, access control, OCR, and formal evaluation are the next steps before production use. With those in place, the approach can reduce document-search effort in legal and many other knowledge-intensive settings.
