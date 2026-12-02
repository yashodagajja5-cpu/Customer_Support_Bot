
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from app.config import (
    CHROMA_DB_PATH,
    CHROMA_COLLECTION_NAME
)


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DB_PATH)
        )

        self.embedding_function = DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            embedding_function=self.embedding_function
        )

    def add_documents(self, chunks: list[dict]):
        if not chunks:
            return 0

        existing_count = self.collection.count()

        texts = [chunk["text"] for chunk in chunks]

        ids = [
            f"document_{existing_count + i}"
            for i in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=texts,
            metadatas=[
                chunk["metadata"] for chunk in chunks
            ]
        )

        return len(chunks)

    def search(self, query: str, top_k: int = 4):

        count = self.collection.count()

        if count == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(top_k, count)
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
