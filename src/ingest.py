import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import warnings
warnings.filterwarnings("ignore")

import mailbox
import chromadb
from chromadb.utils import embedding_functions
from tqdm import tqdm

MBOX_PATH = "data/emails.mbox"
CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "emails"

def extract_email_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(errors="ignore")
        return ""
    payload = msg.get_payload(decode=True)
    return payload.decode(errors="ignore") if payload else ""

def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def main():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=embed_fn,
    )

    mbox = mailbox.mbox(MBOX_PATH)
    documents, metadatas, ids = [], [], []

    for i, msg in enumerate(tqdm(mbox, desc="Processing emails")):
        subject = msg.get("subject", "(no subject)")
        sender = msg.get("from", "unknown")
        date = msg.get("date", "")
        body = extract_email_body(msg)

        if not body.strip():
            continue

        chunks = chunk_text(body)
        for j, chunk in enumerate(chunks):
            doc_text = f"Subject: {subject}\nFrom: {sender}\n\n{chunk}"
            documents.append(doc_text)
            metadatas.append({
                "sender": sender,
                "subject": subject,
                "date": date,
            })
            ids.append(f"email_{i}_chunk_{j}")

    collection.add(documents=documents, metadatas=metadatas, ids=ids)
    print(f"\n✅ Ingested {collection.count()} chunks from {len(list(mbox))} emails")

if __name__ == "__main__":
    main()