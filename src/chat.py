from rag import ask

def main():
    print("📬 Inbox-AI ready. Ask anything about your emails. Type 'exit' to quit.\n")
    while True:
        q = input("You: ").strip()
        if not q:
            continue
        if q.lower() in ("exit", "quit"):
            break

        answer, sources, distances = ask(q)

        print(f"\n🤖 Assistant: {answer}\n")
        print("📎 Sources used (lower distance = more relevant):")
        for src, dist in zip(sources, distances):
            print(f"   • {src['subject']} — from {src['sender']} (dist={dist:.3f})")
        print()

if __name__ == "__main__":
    main()