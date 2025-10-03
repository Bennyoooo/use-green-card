"""
Knowledge Base - Vector storage and semantic search for documents
"""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from pathlib import Path
import config


class KnowledgeBase:
    """Vector database for semantic search over documents"""

    def __init__(self, collection_name: str = "niw_documents"):
        """
        Initialize ChromaDB knowledge base

        Args:
            collection_name: Name of the collection to use
        """
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(config.CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "NIW application documents and evidence"}
        )

        # Initialize embedding model
        self.embedding_model = SentenceTransformer(config.EMBEDDING_MODEL)

    def add_document(self, document_id: str, text: str, metadata: Dict = None):
        """
        Add a full document to the knowledge base

        Args:
            document_id: Unique document identifier
            text: Full document text
            metadata: Optional metadata (doc type, user_id, etc.)
        """
        # Split into chunks
        chunks = self._chunk_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)

        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks).tolist()

        # Create IDs for each chunk
        chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]

        # Create metadata for each chunk
        chunk_metadata = []
        for i, chunk in enumerate(chunks):
            chunk_meta = {
                "document_id": document_id,
                "chunk_index": i,
                "chunk_count": len(chunks),
                **(metadata or {})
            }
            chunk_metadata.append(chunk_meta)

        # Add to collection
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=chunk_metadata
        )

    def search(self, query: str, n_results: int = 5,
              filter_metadata: Dict = None) -> List[Dict]:
        """
        Semantic search in the knowledge base

        Args:
            query: Search query text
            n_results: Number of results to return
            filter_metadata: Optional metadata filter (e.g., {"document_type": "cv"})

        Returns:
            List of matching chunks with metadata
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()

        # Search
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where=filter_metadata
        )

        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    "id": results['ids'][0][i],
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })

        return formatted_results

    def search_by_document_id(self, document_id: str) -> List[Dict]:
        """
        Get all chunks for a specific document

        Args:
            document_id: Document ID

        Returns:
            List of chunks
        """
        return self.search(
            query="",  # Empty query
            n_results=100,  # Get many results
            filter_metadata={"document_id": document_id}
        )

    def delete_document(self, document_id: str):
        """
        Delete all chunks of a document

        Args:
            document_id: Document ID to delete
        """
        # Get all chunk IDs for this document
        results = self.collection.get(
            where={"document_id": document_id}
        )

        if results['ids']:
            self.collection.delete(ids=results['ids'])

    def get_relevant_evidence(self, claim: str, niw_prong: int = None,
                             n_results: int = 5) -> List[Dict]:
        """
        Find evidence relevant to a specific claim or NIW prong

        Args:
            claim: The claim to find evidence for
            niw_prong: Optional prong number (1, 2, or 3)
            n_results: Number of evidence items to return

        Returns:
            List of relevant evidence chunks
        """
        filter_meta = {}
        if niw_prong:
            filter_meta["niw_prong"] = niw_prong

        return self.search(claim, n_results=n_results, filter_metadata=filter_meta)

    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Split text into overlapping chunks

        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (characters)
            overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence ending
                for punct in ['. ', '.\n', '! ', '? ']:
                    last_punct = text[start:end].rfind(punct)
                    if last_punct > chunk_size * 0.6:  # At least 60% through
                        end = start + last_punct + 1
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap if end < len(text) else end

        return chunks

    def build_context_for_claim(self, claim: str, max_context_length: int = 2000) -> str:
        """
        Build context string for a claim by retrieving relevant chunks

        Args:
            claim: The claim to build context for
            max_context_length: Maximum length of context

        Returns:
            Context string with relevant information
        """
        results = self.search(claim, n_results=5)

        context_parts = []
        current_length = 0

        for result in results:
            text = result['text']
            if current_length + len(text) <= max_context_length:
                context_parts.append(text)
                current_length += len(text)
            else:
                # Add partial text to fill remaining space
                remaining = max_context_length - current_length
                if remaining > 100:  # Only add if meaningful
                    context_parts.append(text[:remaining] + "...")
                break

        return "\n\n".join(context_parts)

    def get_collection_stats(self) -> Dict:
        """Get statistics about the knowledge base"""
        count = self.collection.count()

        return {
            "total_chunks": count,
            "collection_name": self.collection.name,
            "embedding_model": config.EMBEDDING_MODEL
        }


class EvidenceMatcher:
    """Match claims with supporting evidence from knowledge base"""

    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base

    def match_evidence_to_arguments(self, niw_arguments: Dict) -> Dict:
        """
        Match evidence to NIW arguments

        Args:
            niw_arguments: Dict with prong_1, prong_2, prong_3 arguments

        Returns:
            Dict with matched evidence for each prong
        """
        matched = {
            "prong_1": [],
            "prong_2": [],
            "prong_3": []
        }

        for prong in ["prong_1", "prong_2", "prong_3"]:
            if prong not in niw_arguments:
                continue

            argument = niw_arguments[prong]

            # Extract key points
            key_points = argument.get('key_points', [])
            if isinstance(argument, dict) and 'argument' in argument:
                # Also search main argument text
                key_points.append(argument['argument'][:500])

            # Find evidence for each point
            for point in key_points:
                if isinstance(point, str) and len(point) > 20:
                    evidence = self.kb.search(point, n_results=3)
                    matched[prong].extend(evidence)

        return matched

    def find_strongest_evidence(self, category: str = None,
                              n_results: int = 10) -> List[Dict]:
        """
        Find strongest evidence items

        Args:
            category: Optional category filter (publication, award, etc.)
            n_results: Number of items to return

        Returns:
            List of evidence items
        """
        # Search for high-impact keywords
        high_impact_queries = [
            "published",
            "citation",
            "award",
            "recognition",
            "innovation",
            "impact"
        ]

        all_evidence = []
        for query in high_impact_queries:
            filter_meta = {"category": category} if category else None
            results = self.kb.search(query, n_results=3, filter_metadata=filter_meta)
            all_evidence.extend(results)

        # Deduplicate by ID
        seen_ids = set()
        unique_evidence = []
        for item in all_evidence:
            if item['id'] not in seen_ids:
                seen_ids.add(item['id'])
                unique_evidence.append(item)

        return unique_evidence[:n_results]


# Singleton instance
_kb_instance = None

def get_knowledge_base(collection_name: str = "niw_documents") -> KnowledgeBase:
    """Get or create knowledge base instance"""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase(collection_name)
    return _kb_instance
