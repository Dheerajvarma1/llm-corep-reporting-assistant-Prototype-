import ollama


class LLMNotAvailable(Exception):
    pass


class OllamaLLM:
    def __init__(self, model: str = "qwen2.5:7b-instruct"):
        self.model = model
        try:
            ollama.list()
        except Exception:
            raise LLMNotAvailable(
                "Ollama is not running or not installed. "
                "Please install Ollama and pull the model."
            )

    # --------------------------------------------------
    # 1️⃣ GENERIC GENERATION (USED FOR EXPLANATION MODE)
    # --------------------------------------------------
    def generate(self, prompt: str) -> str:
        """
        Generic controlled text generation.
        Used ONLY where free-form explanation is required.
        """

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a regulatory reporting assistant. "
                        "Follow the instructions in the prompt strictly. "
                        "Do not invent regulatory content."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )

        return response["message"]["content"]

    # --------------------------------------------------
    # 2️⃣ CLASSIFICATION CALL (NO RAG, NO COORDINATES)
    # --------------------------------------------------
    def classify(self, user_query: str) -> str:
        """
        Identify ONLY the regulatory concept and numeric value.
        NEVER decide COREP placement.
        """

        prompt = f"""
You are a regulatory reporting assistant.

Your task is ONLY to identify:
1. The regulatory concept being referred to
   (one of: CET1, AT1, TIER2, UNKNOWN)
2. Any numeric value and currency mentioned

STRICT RULES:
- Do NOT provide COREP template names
- Do NOT provide row numbers
- Do NOT provide column numbers
- Do NOT explain anything
- Do NOT guess

Return ONLY valid JSON in this exact format:

{{
  "concept": "CET1 | AT1 | TIER2 | UNKNOWN",
  "value": number or null,
  "currency": "GBP | EUR | USD | null"
}}

User question:
{user_query}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": "You output ONLY valid JSON."},
                {"role": "user", "content": prompt},
            ],
        )

        return response["message"]["content"]

    # --------------------------------------------------
    # 3️⃣ EXPLANATION CALL (WITH RAG, NO COORDINATES)
    # --------------------------------------------------
    def explain(
        self,
        concept: str,
        template: str,
        row: str,
        column: str,
        retrieved_rules: str,
    ) -> str:
        """
        Explain WHY the placement is correct.
        Placement is already decided outside the LLM.
        """

        prompt = f"""
You are a regulatory reporting assistant.

Explain WHY the following reporting placement is correct.

STRICT RULES:
- Use ONLY the provided regulatory text
- Cite CRR articles where relevant
- Do NOT invent template, row, or column numbers
- Do NOT explain how the placement was chosen

Reporting placement (already determined):
- Concept: {concept}
- Template: {template}
- Row: {row}
- Column: {column}

Regulatory text:
{retrieved_rules}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "Provide a clear regulatory explanation.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        return response["message"]["content"]