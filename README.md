# Inbox-AI

RAG-based email assistant using ChromaDB, Groq Llama, and MLflow.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key_here" > .env
```

## Run

```bash
python data/generate_emails.py
python src/ingest.py
python src/chat.py
```

## Stack

- **Embedding:** all-MiniLM-L6-v2 (384-dim, local)
- **Vector DB:** ChromaDB
- **LLM:** Llama 3.3 70B via Groq
- **Tracking:** MLflow
- **Orchestration:** Airflow