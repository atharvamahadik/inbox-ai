import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
from groq import Groq

load_dotenv()

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "emails"
LLM_MODEL = "llama-3.3-70b-versatile"
TOP_K = 5

_chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
_embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
_collection = _chroma_client.get_collection(
    name=COLLECTION_NAME,
    embedding_function=_embed_fn,
)
_groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an assistant that answers questions about the user's emails.

Rules:
- Use ONLY the email excerpts provided as context.
- If the answer isn't in the context, say "I couldn't find that in your emails."
- Always mention the sender and subject of emails you reference.
- Be concise. 2-4 sentences unless the user asks for more detail."""

def retrieve(query: str, k: int = TOP_K):
    results = _collection.query(query_texts=[query], n_results=k)
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]
    return docs, metas, distances

def ask(query: str, k: int = TOP_K):
    docs, metas, distances = retrieve(query, k=k)
    context = "\n\n---\n\n".join(docs)

    response = _groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
        ],
        temperature=0.2,
    )

    answer = response.choices[0].message.content
    return answer, metas, distances