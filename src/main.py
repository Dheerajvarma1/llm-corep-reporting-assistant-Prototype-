# src/main.py

import json

from .ingestion.pdf_loader import load_pdf
from .ingestion.chunker import chunk_by_article
from .embeddings.embedder import embed_texts
from .vectorstore.faiss_store import FaissStore
from .retrieval.retriever import retrieve
from .llm.ollama_client import OllamaLLM, LLMNotAvailable
from .renderer.table_renderer import render_table
from .renderer.text_renderer import render_explanation
from .intent.intent_classifier import classify_intent


def main():
    # ------------------------------------------------------------
    # 1️⃣ Load PDFs (Ground Truth – CRR / PRA Rules)
    # ------------------------------------------------------------
    pdfs = [
        ("data/pdfs/Own Funds (CRR)_06-02-2026.pdf", "Own Funds (CRR)"),
        ("data/pdfs/Reporting (CRR)_06-02-2026.pdf", "Reporting (CRR)"),
        ("data/pdfs/Regulatory Reporting_06-02-2026.pdf", "Regulatory Reporting"),
    ]

    all_chunks = []
    for path, document_name in pdfs:
        pages = load_pdf(path)
        chunks = chunk_by_article(pages, document_name)
        all_chunks.extend(chunks)

    print(f"Loaded {len(all_chunks)} rule chunks")

    # ------------------------------------------------------------
    # 2️⃣ Build Vector Store (RAG)
    # ------------------------------------------------------------
    texts = [c["text"] for c in all_chunks]
    embeddings = embed_texts(texts)

    store = FaissStore(embeddings.shape[1])
    store.add(embeddings)

    # ------------------------------------------------------------
    # 3️⃣ Load COREP Mapping (DETERMINISTIC PLACEMENT)
    # ------------------------------------------------------------
    with open("data/corep_mapping.json", "r") as f:
        corep_mapping = json.load(f)

    # ------------------------------------------------------------
    # 4️⃣ Initialize LLM
    # ------------------------------------------------------------
    try:
        llm = OllamaLLM(model="qwen2.5:7b-instruct")
    except LLMNotAvailable as e:
        print(e)
        return

    # ------------------------------------------------------------
    # 5️⃣ Interactive Loop
    # ------------------------------------------------------------
    while True:
        question = input("\nAsk your reporting question (or type 'exit'): ").strip()
        if question.lower() == "exit":
            break

        intent = classify_intent(question)

        # --------------------------------------------------------
        # Retrieve relevant rules (RAG)
        # --------------------------------------------------------
        rules = retrieve(question, all_chunks, store)
        if not rules:
            print("No relevant rules found.")
            continue

        rules_text = "\n\n".join(
            f"[{r['metadata']['document']} | Article {r['metadata']['article']} | Page {r['metadata']['page']}]\n"
            f"{r['text']}"
            for r in rules
        )

        # --------------------------------------------------------
        # 🟦 EXPLANATION MODE (PARAGRAPH ONLY)
        # --------------------------------------------------------
        if intent == "explanation":
            prompt = f"""
You are a regulatory reporting assistant.

STRICT RULES (DO NOT VIOLATE):
- Use ONLY the provided rule text
- Answer ONLY in continuous paragraphs
- Cite CRR article numbers explicitly
- Do NOT infer or combine rules unless explicitly stated
- Do NOT mention COREP templates, rows, or columns

Rule text:
{rules_text}

Question:
{question}

Answer:
"""
            answer = llm.generate(prompt)
            render_explanation(answer)

        # --------------------------------------------------------
        # 🟩 REPORTING MODE (STRUCTURED + DETERMINISTIC)
        # --------------------------------------------------------
        else:
            # ----------------------------------------------------
            # 1️⃣ LLM CLASSIFICATION (NO PLACEMENT)
            # ----------------------------------------------------
            classification_json = llm.classify(question)

            try:
                classification = json.loads(classification_json)
            except json.JSONDecodeError:
                print("Failed to parse classification output.")
                continue

            concept = classification.get("concept")
            value = classification.get("value")
            currency = classification.get("currency")

            if concept not in corep_mapping:
                print(f"No COREP mapping found for concept: {concept}")
                continue

            placement = corep_mapping[concept]

            # ----------------------------------------------------
            # 2️⃣ BUILD STRUCTURED OUTPUT (NO AI)
            # ----------------------------------------------------
            output = {
                "template": placement["template"],
                "row": placement["row"],
                "column": placement["column"],
                "value": value,
                "currency": currency,
                "source": placement["source"],
            }

            render_table(output)

            # ----------------------------------------------------
            # 3️⃣ EXPLANATION (RULE-BASED, NO COORDINATES)
            # ----------------------------------------------------
            explanation = llm.explain(
                concept=concept,
                template=placement["template"],
                row=placement["row"],
                column=placement["column"],
                retrieved_rules=rules_text,
            )

            render_explanation(explanation)


if __name__ == "__main__":
    main()