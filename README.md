# DocuMind

RAG assistant that answers questions from PDF/Word files with document + page citations.
See [METHODOLOGY.md](METHODOLOGY.md) for architecture and the implemented-vs-planned status.

## Quick start
```bash
pip install -r requirements.txt
cp .env.example .env        # set provider
streamlit run app.py
```
LLM: run [Ollama](https://ollama.com) locally (`ollama pull llama3.2`) or set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`.

## Tests
```bash
pytest -q
```

## Docker
```bash
docker build -t documind . && docker run -p 8501:8501 --env-file .env documind
```
