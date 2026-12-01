
import chromadb
from sentence_transformers import SentenceTransformer

from app.config import (
    CHROMA_DB_PATH,
    CHROMA_COLLECTION_NAME,
    EMBEDDING_MODEL
)


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DB_PATH)
        )

        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME
        )

        self.embedding_model = SentenceTransformer(
            EMBEDDING_MODEL
        )

    def add_documents(self, chunks: list[dict]):
        if not chunks:
            return 0

        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.embedding_model.encode(
            texts,
            convert_to_numpy=True
        ).tolist()

        existing_count = self.collection.count()

        ids = [
            f"document_{existing_count + i}"
            for i in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=[
                chunk["metadata"] for chunk in chunks
            ]
        )

        return len(chunks)

    def search(self, query: str, top_k: int = 4):
        if self.collection.count() == 0:
            return []

        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        ).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, self.collection.count())
        )

        matches = []

        for i, document in enumerate(results["documents"][0]):
            matches.append({
                "text": document,
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })

        return matches


vector_store = VectorStore()
