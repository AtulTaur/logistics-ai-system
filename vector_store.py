"""
Vector Store Manager
Handles embeddings and semantic search using FAISS
"""
import os
from typing import List, Dict, Tuple
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer


class VectorStoreManager:
    """Manage vector embeddings and similarity search"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize vector store
        
        Args:
            model_name: Sentence transformer model for embeddings
        """
        print(f"Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        
        # FAISS index
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        
        # Metadata storage (maps index position to document info)
        self.metadata_store: List[Dict] = []
        
        # Document tracking
        self.doc_id_to_indices: Dict[str, List[int]] = {}
        
        print(f"Vector store initialized (dimension: {self.embedding_dim})")
    
    def add_document(self, doc_id: str, chunks: List[Dict]) -> None:
        """
        Add document chunks to vector store
        
        Args:
            doc_id: Document identifier
            chunks: List of chunk dictionaries with 'text' field
        """
        if not chunks:
            return
        
        # Extract text from chunks
        texts = [chunk["text"] for chunk in chunks]
        
        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True
        )
        
        # Add to FAISS index
        start_idx = len(self.metadata_store)
        self.index.add(embeddings.astype('float32'))
        
        # Store metadata
        indices = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            idx = start_idx + i
            indices.append(idx)
            
            self.metadata_store.append({
                "doc_id": doc_id,
                "chunk_index": chunk["index"],
                "text": chunk["text"],
                "length": chunk["length"],
                "embedding": embedding
            })
        
        # Track document indices
        self.doc_id_to_indices[doc_id] = indices
        
        print(f"Added {len(chunks)} chunks to vector store (total: {len(self.metadata_store)})")
    
    def search(self, query: str, doc_id: str, top_k: int = 5) -> List[Dict]:
        """
        Search for relevant chunks in a specific document
        
        Args:
            query: Search query
            doc_id: Document to search in
            top_k: Number of results to return
            
        Returns:
            List of relevant chunks with similarity scores
        """
        if doc_id not in self.doc_id_to_indices:
            return []
        
        # Get document-specific indices
        doc_indices = self.doc_id_to_indices[doc_id]
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        )[0]
        
        # Search only within this document's chunks
        doc_embeddings = np.array([
            self.metadata_store[idx]["embedding"]
            for idx in doc_indices
        ]).astype('float32')
        
        # Create temporary index for this document
        temp_index = faiss.IndexFlatL2(self.embedding_dim)
        temp_index.add(doc_embeddings)
        
        # Search
        k = min(top_k, len(doc_indices))
        distances, indices = temp_index.search(
            query_embedding.reshape(1, -1).astype('float32'),
            k
        )
        
        # Convert distances to similarity scores (0-1 range)
        # L2 distance -> similarity: higher distance = lower similarity
        # Normalize using exponential decay
        max_distance = 2.0  # Theoretical max for normalized embeddings
        similarities = np.exp(-distances[0] / max_distance)
        
        # Build results
        results = []
        for idx, similarity in zip(indices[0], similarities):
            original_idx = doc_indices[idx]
            metadata = self.metadata_store[original_idx].copy()
            metadata["similarity"] = float(similarity)
            results.append(metadata)
        
        return results
    
    def remove_document(self, doc_id: str) -> None:
        """
        Remove document from vector store
        
        Note: FAISS doesn't support deletion efficiently, so we mark as deleted
        In production, rebuild index periodically
        """
        if doc_id in self.doc_id_to_indices:
            # Mark chunks as deleted (simple approach for POC)
            for idx in self.doc_id_to_indices[doc_id]:
                if idx < len(self.metadata_store):
                    self.metadata_store[idx]["deleted"] = True
            
            del self.doc_id_to_indices[doc_id]
    
    def get_document_chunks(self, doc_id: str) -> List[Dict]:
        """Get all chunks for a document"""
        if doc_id not in self.doc_id_to_indices:
            return []
        
        return [
            self.metadata_store[idx]
            for idx in self.doc_id_to_indices[doc_id]
            if not self.metadata_store[idx].get("deleted", False)
        ]
    
    def calculate_chunk_agreement(self, chunks: List[Dict]) -> float:
        """
        Calculate semantic agreement between retrieved chunks
        
        Higher agreement suggests more consistent/reliable information
        
        Args:
            chunks: List of chunk dictionaries with embeddings
            
        Returns:
            Agreement score (0-1)
        """
        if len(chunks) < 2:
            return 1.0
        
        # Get embeddings
        embeddings = [chunk["embedding"] for chunk in chunks]
        
        # Calculate pairwise cosine similarities
        similarities = []
        for i in range(len(embeddings)):
            for j in range(i + 1, len(embeddings)):
                # Cosine similarity
                sim = np.dot(embeddings[i], embeddings[j]) / (
                    np.linalg.norm(embeddings[i]) * np.linalg.norm(embeddings[j])
                )
                similarities.append(sim)
        
        # Return average similarity
        return float(np.mean(similarities)) if similarities else 1.0
