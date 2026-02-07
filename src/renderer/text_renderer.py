# src/renderer/text_renderer.py

def render_explanation(answer_text: str):
    """
    Render explanatory (paragraph-style) regulatory answers.
    """
    print("\n--- Regulatory Explanation ---\n")
    print(answer_text.strip())
    print("\n------------------------------\n")