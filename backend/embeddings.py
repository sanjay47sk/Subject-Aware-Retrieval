import os
import numpy as np
from typing import List, Union
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


class EmbeddingManager:
    _instance = None

    def __new__(cls, model_name: str = None):
        if cls._instance is None:
            cls._instance = super(EmbeddingManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, model_name: str = None):
        if getattr(self, "_initialized", False):
            return

        self.model_name = model_name or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        print(f"[EmbeddingManager] Initializing embedding model: {self.model_name}...")
        try:
            self.model = SentenceTransformer(self.model_name)
            if hasattr(self.model, "get_embedding_dimension"):
                self.dimension = self.model.get_embedding_dimension()
            else:
                self.dimension = self.model.get_sentence_embedding_dimension()
            print(f"[EmbeddingManager] Model loaded successfully. Dimension: {self.dimension}")
        except Exception as e:
            print(f"[EmbeddingManager] Warning: Failed to load {self.model_name}: {e}. Falling back to all-MiniLM-L6-v2")
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            if hasattr(self.model, "get_embedding_dimension"):
                self.dimension = self.model.get_embedding_dimension()
            else:
                self.dimension = self.model.get_sentence_embedding_dimension()
        
        self._initialized = True

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """Embeds a list of texts and returns L2-normalized float32 numpy array."""
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True
        )
        return np.asarray(embeddings, dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Embeds a single query string into a 1D/2D float32 normalized array."""
        embedding = self.model.encode(
            query,
            show_progress_bar=False,
            normalize_embeddings=True
        )
        return np.asarray(embedding, dtype=np.float32).reshape(1, -1)


_global_embedder = None


def get_embedding_manager() -> EmbeddingManager:
    global _global_embedder
    if _global_embedder is None:
        _global_embedder = EmbeddingManager()
    return _global_embedder
