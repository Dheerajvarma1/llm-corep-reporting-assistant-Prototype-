# src/retrieval/retriever.py

from ..embeddings.embedder import embed_texts


def retrieve(query, chunks, store, top_k=5):
    """
    Retrieve top-k relevant rule chunks for a query using FAISS.
    Uses the SAME CPU-based embedder as document embeddings.
    """

    # Embed the query (CPU only)
    query_embedding = embed_texts([query])

    # Search the FAISS index
    indices = store.search(query_embedding, top_k)

    # Return the corresponding rule chunks
    return [chunks[i] for i in indices]