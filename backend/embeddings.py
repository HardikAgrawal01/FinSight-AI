import chromadb
from sentence_transformers import SentenceTransformer 
from backend import config

_model = SentenceTransformer(config.EMBEDDING_MODEL_NAME)
_client = chromadb.Client()
_collection = _client.get_or_create_collection(config.CHROMA_COLLECTION_NAME)


def embed_transactions(df) -> None:
    existing_ids = _collection.get(include=[])["ids"]
    if existing_ids:
        _collection.delete(ids=existing_ids)
    # embeds each transaction description and stores it with light metadata
    documents = df["description"].tolist()
    embeddings = _model.encode(documents).tolist()

    metadatas = [
        {
            "date": str(row["date"].date()),
            "category": row["category"],
            "debit": float(row["debit"]),
            "credit": float(row["credit"]),
        }
        for _, row in df.iterrows()
    ]
    ids = [f"txn_{i}" for i in range(len(df))]
    
    _collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas, # type: ignore
    )


def query_similar(question: str, n_results: int = 10, max_distance: float = 1.25) -> list[dict]:
    count = _collection.count()
    if count == 0:
        return []
    query_embedding = _model.encode([question]).tolist()
    results = _collection.query(query_embeddings=query_embedding, n_results=min(n_results, count))

    documents = results["documents"]
    metadatas = results["metadatas"]
    distances = results["distances"]
    if not documents or not metadatas or not distances:
        return []

    matches = []
    for doc, meta, dist in zip(documents[0], metadatas[0], distances[0]):
        if dist <= max_distance:
            matches.append({"description": doc, **meta})
    return matches