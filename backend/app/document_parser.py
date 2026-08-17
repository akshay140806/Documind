"""
Multi-Format Enterprise Document Parser & Semantic Chunker.
Splits technical documents, manuals, and contracts into coherent contextual chunks.
"""

import re
import uuid
from typing import List, Tuple
from .models import DocumentChunk, DocumentMetadata
from datetime import datetime


class DocumentParser:
    """
    Parses unstructured text files, markdown, and reports into clean semantic chunks.
    """

    @staticmethod
    def clean_text(text: str) -> str:
        """Removes extraneous carriage returns and normalizes whitespace."""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @classmethod
    def parse_document(
        cls,
        raw_text: str,
        filename: str,
        title: str = "",
        chunk_size: int = 500,
        chunk_overlap: int = 80
    ) -> Tuple[DocumentMetadata, List[DocumentChunk]]:
        """
        Parses raw text, extracts markdown section headers, and generates overlapping semantic chunks.
        """
        doc_id = str(uuid.uuid4())[:8]
        cleaned_text = cls.clean_text(raw_text)
        
        doc_title = title if title else (filename.rsplit(".", 1)[0].replace("_", " ").title())
        
        # Split by Markdown sections or logical paragraphs
        lines = cleaned_text.split("\n")
        current_header = "Introduction / Overview"
        sections = []
        current_block = []

        for line in lines:
            header_match = re.match(r"^#{1,4}\s+(.+)$", line.strip())
            if header_match:
                if current_block:
                    sections.append((current_header, "\n".join(current_block)))
                    current_block = []
                current_header = header_match.group(1).strip()
            else:
                current_block.append(line)

        if current_block:
            sections.append((current_header, "\n".join(current_block)))

        # Chunk each section with overlap
        chunks: List[DocumentChunk] = []
        chunk_idx = 0

        for section_header, section_text in sections:
            section_text = section_text.strip()
            if not section_text:
                continue

            words = section_text.split()
            if len(words) <= chunk_size:
                chunk_id = f"{doc_id}_c{chunk_idx}"
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    doc_id=doc_id,
                    doc_title=doc_title,
                    chunk_index=chunk_idx,
                    section_header=section_header,
                    content=section_text,
                    char_length=len(section_text)
                ))
                chunk_idx += 1
            else:
                # Sliding window over words
                start = 0
                while start < len(words):
                    end = min(start + chunk_size, len(words))
                    chunk_content = " ".join(words[start:end])
                    chunk_id = f"{doc_id}_c{chunk_idx}"
                    chunks.append(DocumentChunk(
                        chunk_id=chunk_id,
                        doc_id=doc_id,
                        doc_title=doc_title,
                        chunk_index=chunk_idx,
                        section_header=section_header,
                        content=chunk_content,
                        char_length=len(chunk_content)
                    ))
                    chunk_idx += 1
                    if end >= len(words):
                        break
                    start += (chunk_size - chunk_overlap)

        metadata = DocumentMetadata(
            id=doc_id,
            filename=filename,
            title=doc_title,
            file_type=filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt",
            total_chunks=len(chunks),
            char_count=len(cleaned_text),
            uploaded_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
            tags=[metadata_tag for metadata_tag in [metadata_t.lower() for metadata_t in doc_title.split()] if len(metadata_tag) > 3][:4]
        )

        return metadata, chunks
