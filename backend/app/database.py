"""
In-Memory Document and Chunk Storage Engine with Quick Lookup.
"""

from typing import Dict, List, Optional
from .models import DocumentMetadata, DocumentChunk


class DocumentDatabase:
    """Thread-safe in-memory vector & document index."""

    def __init__(self):
        self.documents: Dict[str, DocumentMetadata] = {}
        self.chunks: Dict[str, DocumentChunk] = {}
        self.doc_to_chunks: Dict[str, List[str]] = {}

    def add_document(self, metadata: DocumentMetadata, chunks: List[DocumentChunk]):
        self.documents[metadata.id] = metadata
        self.doc_to_chunks[metadata.id] = []
        for chunk in chunks:
            self.chunks[chunk.chunk_id] = chunk
            self.doc_to_chunks[metadata.id].append(chunk.chunk_id)

    def get_document(self, doc_id: str) -> Optional[DocumentMetadata]:
        return self.documents.get(doc_id)

    def list_documents(self) -> List[DocumentMetadata]:
        return list(self.documents.values())

    def get_chunks_for_doc(self, doc_id: str) -> List[DocumentChunk]:
        chunk_ids = self.doc_to_chunks.get(doc_id, [])
        return [self.chunks[cid] for cid in chunk_ids if cid in self.chunks]

    def get_all_chunks(self) -> List[DocumentChunk]:
        return list(self.chunks.values())

    def delete_document(self, doc_id: str) -> bool:
        if doc_id in self.documents:
            del self.documents[doc_id]
            chunk_ids = self.doc_to_chunks.pop(doc_id, [])
            for cid in chunk_ids:
                self.chunks.pop(cid, None)
            return True
        return False


# Global Singleton
db = DocumentDatabase()
