# Mini RAG Service

This project provides a minimal retrieval augmented generation (RAG) CLI.
It answers questions based on a small set of facts and avoids hallucination
by returning `is_known=false` when a fact is not confidently retrieved.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r mini_rag/requirements.txt
cp .env.example .env  # add your OPENAI_API_KEY
```

## Usage

```bash
python mini_rag/qa_rag_nastya.py "<your question>"
```

The script prints a JSON object following the `Answer` schema.

## Files

- `mini_rag/facts.jsonl` – list of facts used for retrieval.
- `mini_rag/qa_rag_nastya.py` – main CLI script.
- `mini_rag/logs/requests.log` – request log (created on first run).
