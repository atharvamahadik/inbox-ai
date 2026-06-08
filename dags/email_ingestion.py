from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "src")
)

default_args = {
    "owner": "inbox-ai",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}

def fetch_new_emails(**context):
    print("Fetching new emails...")
    print("(In production: Gmail API call with OAuth token + watermark logic)")
    return "fetched 0 new emails (placeholder)"

def run_ingestion(**context):
    from ingest import main as ingest_main
    ingest_main()
    return "ingestion complete"

def log_run_metrics(**context):
    import mlflow
    import chromadb
    from chromadb.utils import embedding_functions

    client = chromadb.PersistentClient(path="chroma_db")
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    collection = client.get_collection(name="emails", embedding_function=embed_fn)
    chunk_count = collection.count()

    mlflow.set_experiment("inbox-ai-ingestion")
    with mlflow.start_run():
        mlflow.log_param("trigger", "scheduled")
        mlflow.log_param("dag_run_date", context["ds"])
        mlflow.log_metric("total_chunks_in_corpus", chunk_count)
        mlflow.log_metric("ingestion_status", 1)

    return f"logged metrics for {chunk_count} chunks"

with DAG(
    dag_id="email_ingestion_pipeline",
    description="Fetches new emails, re-embeds, updates ChromaDB, logs metrics",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule_interval=timedelta(hours=6),
    catchup=False,
    max_active_runs=1,
    tags=["rag", "ingestion", "inbox-ai"],
) as dag:

    fetch = PythonOperator(
        task_id="fetch_new_emails",
        python_callable=fetch_new_emails,
    )

    ingest = PythonOperator(
        task_id="run_ingestion",
        python_callable=run_ingestion,
    )

    log = PythonOperator(
        task_id="log_run_metrics",
        python_callable=log_run_metrics,
    )

    fetch >> ingest >> log