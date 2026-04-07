"""
RAG Pipeline
Retrieval-Augmented Generation with confidence scoring and guardrails
"""
import os
import re
from typing import Dict, List, Any
import ollama


class RAGPipeline:
    """RAG implementation with Ollama (open-source LLMs)"""
    
    def __init__(self, vector_manager):
        """
        Initialize RAG pipeline
        
        Args:
            vector_manager: VectorStoreManager instance
        """
        self.vector_manager = vector_manager
        
        # Use Ollama with open-source models
        # Recommended: llama3.1 (best quality) or mistral (faster)
        self.model = os.getenv("OLLAMA_MODEL", "llama3.1")
        
        # Check if Ollama is running and model is available
        try:
            ollama.list()
            print(f"RAG Pipeline initialized with Ollama model: {self.model}")
        except Exception as e:
            print(f"Warning: Ollama not detected. Please install Ollama and run 'ollama pull {self.model}'")
            print("Visit: https://ollama.ai/")
    
    def answer_question(
        self,
        document_id: str,
        question: str,
        confidence_threshold: float = 0.5,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Answer question using RAG
        
        Process:
        1. Retrieve relevant chunks
        2. Generate answer with Claude
        3. Calculate confidence score
        4. Apply guardrails
        
        Args:
            document_id: Document to search
            question: User question
            confidence_threshold: Minimum confidence required
            top_k: Number of chunks to retrieve
            
        Returns:
            Dictionary with answer, sources, and confidence
        """
        # Step 1: Retrieve relevant chunks
        retrieved_chunks = self.vector_manager.search(
            query=question,
            doc_id=document_id,
            top_k=top_k
        )
        
        if not retrieved_chunks:
            return {
                "answer": "Not found in document",
                "sources": [],
                "confidence": 0.0
            }
        
        # Step 2: Calculate retrieval confidence
        retrieval_confidence = self._calculate_retrieval_confidence(retrieved_chunks)
        
        # Step 3: Check if we have good enough context
        if retrieval_confidence < confidence_threshold:
            return {
                "answer": "Insufficient relevant information found in document",
                "sources": self._format_sources(retrieved_chunks),
                "confidence": retrieval_confidence
            }
        
        # Step 4: Generate answer with Claude
        answer, answer_confidence = self._generate_answer(question, retrieved_chunks)
        
        # Step 5: Calculate final confidence
        final_confidence = self._calculate_final_confidence(
            retrieval_confidence,
            answer_confidence,
            retrieved_chunks
        )
        
        return {
            "answer": answer,
            "sources": self._format_sources(retrieved_chunks),
            "confidence": final_confidence
        }
    
    def _calculate_retrieval_confidence(self, chunks: List[Dict]) -> float:
        """
        Calculate confidence based on retrieval quality
        
        Factors:
        - Top chunk similarity score
        - Agreement between retrieved chunks
        - Number of relevant chunks
        """
        if not chunks:
            return 0.0
        
        # Top similarity score (most important)
        top_similarity = chunks[0]["similarity"]
        
        # Chunk agreement
        agreement = self.vector_manager.calculate_chunk_agreement(chunks)
        
        # Decay factor for number of chunks
        # Having 2-3 relevant chunks is good, too many or too few is suspicious
        optimal_chunks = 3
        chunk_factor = 1.0 - abs(len(chunks) - optimal_chunks) * 0.1
        chunk_factor = max(0.5, min(1.0, chunk_factor))
        
        # Weighted combination
        confidence = (
            top_similarity * 0.6 +
            agreement * 0.3 +
            chunk_factor * 0.1
        )
        
        return min(1.0, max(0.0, confidence))
    
    def _generate_answer(self, question: str, chunks: List[Dict]) -> tuple[str, float]:
        """
        Generate answer using Ollama
        
        Returns:
            (answer_text, answer_confidence)
        """
        # Prepare context from chunks
        context = self._prepare_context(chunks)
        
        # Create prompt with strict instructions
        prompt = f"""You are a helpful AI assistant answering questions about a logistics document. 

CRITICAL INSTRUCTIONS:
- Answer ONLY based on the provided context
- If the information is not in the context, say "Not found in document"
- Be specific and cite information directly from the context
- Do not make assumptions or add information not in the context
- Keep answers concise and factual

CONTEXT FROM DOCUMENT:
{context}

QUESTION: {question}

Provide your answer below. If you're uncertain, indicate that clearly."""

        try:
            # Call Ollama API
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "temperature": 0.1,  # Low temperature for factual answers
                    "top_p": 0.9,
                    "num_predict": 500,  # Max tokens for answer
                }
            )
            
            answer = response['response'].strip()
            
            # Estimate answer confidence based on Ollama's response
            answer_confidence = self._estimate_answer_confidence(answer, context)
            
            return answer, answer_confidence
            
        except Exception as e:
            print(f"Error calling Ollama API: {e}")
            return f"Error generating answer: {str(e)}", 0.0
    
    def _prepare_context(self, chunks: List[Dict]) -> str:
        """Format chunks into context for Claude"""
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"[Source {i}] (Relevance: {chunk['similarity']:.2f})\n{chunk['text']}"
            )
        
        return "\n\n".join(context_parts)
    
    def _estimate_answer_confidence(self, answer: str, context: str) -> float:
        """
        Estimate confidence in the generated answer
        
        Heuristics:
        - Answers with specific facts are more confident
        - Answers that say "not found" have low confidence
        - Longer, detailed answers are more confident
        - Answers with uncertainty phrases have lower confidence
        """
        answer_lower = answer.lower()
        
        # Check for uncertainty indicators
        uncertainty_phrases = [
            "not found", "don't know", "unclear", "cannot determine",
            "not specified", "not mentioned", "no information",
            "unable to find", "not available", "unsure"
        ]
        
        for phrase in uncertainty_phrases:
            if phrase in answer_lower:
                return 0.3
        
        # Check for hedging language
        hedging_phrases = [
            "might be", "could be", "possibly", "perhaps",
            "seems to", "appears to", "likely"
        ]
        
        hedge_count = sum(1 for phrase in hedging_phrases if phrase in answer_lower)
        hedge_penalty = hedge_count * 0.1
        
        # Length factor (more detailed = more confident)
        length_factor = min(1.0, len(answer) / 200)
        
        # Check if answer contains specific information from context
        # (Simple heuristic: does answer overlap with context)
        answer_words = set(answer_lower.split())
        context_words = set(context.lower().split())
        overlap = len(answer_words & context_words)
        overlap_factor = min(1.0, overlap / 20)
        
        # Combine factors
        confidence = (
            length_factor * 0.3 +
            overlap_factor * 0.5 +
            (1.0 - hedge_penalty) * 0.2
        )
        
        return min(1.0, max(0.3, confidence))
    
    def _calculate_final_confidence(
        self,
        retrieval_conf: float,
        answer_conf: float,
        chunks: List[Dict]
    ) -> float:
        """
        Calculate final confidence score
        
        Combines:
        - Retrieval confidence (how relevant are the chunks)
        - Answer confidence (how confident is the generated answer)
        - Coverage (how well do chunks cover the question)
        """
        # Weighted combination
        # Retrieval is most important (if we don't have good context, answer is unreliable)
        final = (
            retrieval_conf * 0.6 +
            answer_conf * 0.4
        )
        
        return round(final, 3)
    
    def _format_sources(self, chunks: List[Dict]) -> List[Dict]:
        """Format source chunks for response"""
        return [
            {
                "text": chunk["text"][:300] + "..." if len(chunk["text"]) > 300 else chunk["text"],
                "similarity": round(chunk["similarity"], 3),
                "chunk_index": chunk["chunk_index"]
            }
            for chunk in chunks
        ]
