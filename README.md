# LLM-Assisted COREP Reporting Assistant (Prototype)

![Status](https://img.shields.io/badge/Status-Prototype-orange) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue)

## Overview

This repository contains a prototype implementation of an LLM-assisted regulatory reporting assistant designed to support analysts preparing **COREP** (`COmmon REporting`) supervisory returns for UK banks subject to the **PRA Rulebook** and the **Capital Requirements Regulation (CRR)**.

The system demonstrates how Large Language Models (LLMs), combined with **Retrieval-Augmented Generation (RAG)** and **deterministic reporting mappings**, can assist in interpreting regulatory requirements and translating them into correct COREP reporting positions while preserving auditability, transparency, and regulatory safety.

> [!IMPORTANT]
> This project is intentionally scoped as a **prototype and decision-support tool** and is **not intended for automated regulatory submission**.

## Problem Context

COREP regulatory reporting requires banks to submit structured supervisory returns reflecting capital composition and prudential metrics. Preparing these returns is challenging because:

*   **Regulatory texts (CRR, PRA Rulebook)** are dense and complex.
*   **COREP templates** are highly structured and rule-driven.
*   Analysts must manually interpret rules and map figures to specific rows and columns.
*   Errors in mapping can lead to regulatory findings.

This prototype explores how LLMs can assist in this process **without compromising regulatory control**.

## Objective of the Prototype

The objective of this prototype is to demonstrate an end-to-end workflow that:

1.  Accepts **natural-language regulatory questions**.
2.  Retrieves relevant regulatory text from authoritative sources.
3.  Provides **controlled regulatory explanations**.
4.  Maps financial figures to **predefined COREP templates, rows, and columns**.
5.  Produces structured, human-readable reporting outputs.
6.  Clearly flags **missing or unsupported reporting cases**.

## Scope and Coverage

### Regulatory Sources
*   **Capital Requirements Regulation (CRR)**
*   **PRA Regulatory Reporting guidance**
*   **COREP Annex I (ITS on Supervisory Reporting)**

### COREP Coverage
*   **Template C 01.00 – Own Funds**
*   Explicit coverage for **Common Equity Tier 1 (CET1)** only.

> [!NOTE]
> The prototype is deliberately limited to a small, well-defined subset of COREP to demonstrate correctness and safety.

## Key Design Principles

### 1. LLM-Assisted, Not LLM-Driven
The LLM is used only to:
*   Interpret regulatory text.
*   Identify regulatory concepts.
*   Generate human-readable explanations.

**The LLM never determines COREP template, row, or column numbers.**

### 2. Deterministic COREP Mapping
COREP rows and columns are reporting specifications, not regulatory rules. They are defined in Annex I of the ITS on Supervisory Reporting.

All COREP placements are defined explicitly in `data/corep_mapping.json`. The system performs a **deterministic lookup** and never infers or guesses reporting positions.

### 3. Safe Failure by Design
If a regulatory concept is not present in the mapping file, the system refuses to produce a COREP placement and explicitly reports that no mapping is available. This behaviour is intentional and essential for regulatory safety.

## High-Level Architecture

```mermaid
graph TD;
    A["User Question"] --> B["Intent Classification"];
    B --> C["Regulatory Text Retrieval (RAG)"];
    C --> D["Concept Identification"];
    D --> E["COREP Mapping Lookup (if applicable)"];
    E --> F["Structured Output"];
    F --> G["Human-Readable Table & Explanation"];
```

## Repository Structure

```
├── src/
│   ├── ingestion/       # PDF loading and chunking
│   ├── embeddings/      # Text embedding generation
│   ├── retrieval/       # Vector search and retrieval
│   ├── llm/             # LLM interaction layer
│   ├── intent/          # Intent classification logic
│   ├── renderer/        # Output rendering (Table/Text)
│   ├── schema/          # Data schemas
│   └── main.py          # Entry point
│
├── data/
│   ├── pdfs/            # Regulatory documents (PDFs)
│   └── corep_mapping.json # Deterministic mapping rules
│
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

## System Behaviour — Demonstrated Scenarios

### Scenario 1 — Regulatory Explanation Query

**Question:**
> "What deductions must be applied to Common Equity Tier 1 capital under the CRR?"

**Behaviour:**
1.  Classified as an explanation query.
2.  Relevant CRR provisions (e.g. Article 36) are retrieved.
3.  A paragraph-based regulatory explanation is produced.
4.  **No COREP templates, rows, or columns are referenced.**

**Proof:** [View Output Screenshot](https://drive.google.com/file/d/1FxdqLK6tmnFwNl1AmtSzO4C8tIp4fX1f/view?usp=sharing)

---

### Scenario 2 — COREP Placement Query (Mapped Concept)

**Question:**
> "A bank has Common Equity Tier 1 (CET1) capital of GBP 120 million. Where should this amount be reported in the COREP templates?"

**Behaviour:**
1.  The concept **CET1** is identified.
2.  A deterministic lookup is performed in `corep_mapping.json`.
3.  The system outputs:
    -   **Template:** C 01.00
    -   **Row:** 0010
    -   **Column:** 010
4.  A structured COREP table is rendered.
5.  CRR text is used only to justify the placement.

**Why this works:** The system uses the following JSON rule to determine the placement:

```json
{
  "CET1": {
    "label": "Common Equity Tier 1 capital",
    "template": "C 01.00",
    "row": "0010",
    "column": "010",
    "source": "COREP Annex I – Commission Implementing Regulation (EU) 2024/8389"
  }
}
```

**Proof:** [View Output Screenshot](https://drive.google.com/file/d/1szkCgDSbP_4LHYUXPPzz8giQvffTKTn6/view?usp=sharing)

---

### Scenario 3 — COREP Placement Query (Unmapped Concept)

**Question:**
> "A bank has Additional Tier 1 (AT1) capital of GBP 45 million. Where should this be reported in COREP?"

**Behaviour:**
1.  The concept **AT1** is identified.
2.  No mapping exists in `corep_mapping.json`.
3.  The system **explicitly reports that no COREP mapping is available**.

**Proof:** [View Output Screenshot](https://drive.google.com/file/d/1HTrgWex-RTaXfmkyLmh_WBkVy0zlGxHt/view?usp=sharing)

## Why COREP Mappings Are Explicit

COREP rows and columns are defined in Annex I of the ITS, not in CRR articles. Allowing an LLM to infer reporting coordinates would:

*   Introduce hallucination risk.
*   Undermine auditability.
*   Be unacceptable in regulated environments.

This prototype correctly separates **Regulatory reasoning (LLM + RAG)** from **Reporting specification (deterministic mapping)**.

## Running the Prototype

### Prerequisites
*   Python **3.10** or later
*   [Ollama](https://ollama.com/) installed and running locally
*   A supported local LLM (e.g. `qwen2.5:7b-instruct`)

### Installation

```bash
pip install -r requirements.txt
```

### Execution

```bash
python -m src.main
```

## Limitations

*   **Prototype only**; not production-ready.
*   Limited COREP coverage.
*   No XBRL or submission file generation.
*   COREP mappings must be maintained manually.

## Disclaimer

> [!WARNING]
> This project is provided for demonstration and educational purposes only. **It does not constitute regulatory advice and must not be used for actual supervisory submissions.**