import faiss
import numpy as np

class FaissStore:
    def __init__(self, dim):
        self.index = faiss.IndexFlatL2(dim)

    def add(self, embeddings):
        self.index.add(embeddings)

    def search(self, query_embedding, k=5):
        _, indices = self.index.search(query_embedding, k)
        return indices[0]