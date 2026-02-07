from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "BAAI/bge-base-en-v1.5",
    device="cpu"
)


def embed_texts(texts):
    return model.encode(texts, convert_to_numpy=True)
