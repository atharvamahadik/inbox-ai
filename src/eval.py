import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["ANONYMIZED_TELEMETRY"] = "False"

import time
import mlflow
from rag import ask, LLM_MODEL, TOP_K

TEST_CASES = [
    {
        "query": "money I owe",
        "expected_keywords": ["rent", "balance", "payment"],
    },
    {
        "query": "when is my final exam",
        "expected_keywords": ["December", "CS6200", "204"],
    },
    {
        "query": "what packages are coming",
        "expected_keywords": ["keyboard", "shipped", "delivered"],
    },
    {
        "query": "performance review",
        "expected_keywords": ["Tuesday", "self-assessment"],
    },
    {
        "query": "rent increase",
        "expected_keywords": ["2400", "2550", "lease"],
    },
]

def evaluate():
    mlflow.set_experiment("inbox-ai-eval")

    with mlflow.start_run():
        mlflow.log_param("llm_model", LLM_MODEL)
        mlflow.log_param("top_k", TOP_K)
        mlflow.log_param("embedding_model", "all-MiniLM-L6-v2")
        mlflow.log_param("chunk_size", 500)
        mlflow.log_param("num_test_cases", len(TEST_CASES))

        total_hits = 0
        total_keywords = 0
        total_latency = 0.0
        total_distance = 0.0

        for i, tc in enumerate(TEST_CASES):
            start = time.time()
            answer, sources, distances = ask(tc["query"])
            latency = time.time() - start
            total_latency += latency

            answer_lower = answer.lower()
            hits = sum(
                1 for kw in tc["expected_keywords"]
                if kw.lower() in answer_lower
            )
            total_hits += hits
            total_keywords += len(tc["expected_keywords"])

            avg_distance = sum(distances) / len(distances) if distances else 0
            total_distance += avg_distance

            mlflow.log_metric("query_latency_sec", latency, step=i)
            mlflow.log_metric("query_avg_retrieval_distance", avg_distance, step=i)
            mlflow.log_metric("query_keyword_hits", hits, step=i)

            print(f"[{i+1}/{len(TEST_CASES)}] {tc['query']!r}")
            print(f"   Answer: {answer[:120]}{'...' if len(answer) > 120 else ''}")
            print(f"   Latency: {latency:.2f}s | Keywords hit: {hits}/{len(tc['expected_keywords'])} | Avg dist: {avg_distance:.3f}")
            print()

        keyword_hit_rate = total_hits / total_keywords
        avg_latency = total_latency / len(TEST_CASES)
        avg_retrieval_distance = total_distance / len(TEST_CASES)

        mlflow.log_metric("keyword_hit_rate", keyword_hit_rate)
        mlflow.log_metric("avg_latency_sec", avg_latency)
        mlflow.log_metric("avg_retrieval_distance", avg_retrieval_distance)

        print("─" * 50)
        print("RUN SUMMARY")
        print("─" * 50)
        print(f"Model:                   {LLM_MODEL}")
        print(f"Keyword hit rate:        {keyword_hit_rate:.1%}")
        print(f"Avg latency:             {avg_latency:.2f}s")
        print(f"Avg retrieval distance:  {avg_retrieval_distance:.3f}")
        print()
        print("Run logged to MLflow. View with: mlflow ui")

if __name__ == "__main__":
    evaluate()