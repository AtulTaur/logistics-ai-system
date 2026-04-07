"""
Document Processing Module
Handles text extraction and intelligent chunking
"""
import re
from typing import List, Dict
from pathlib import Path

import PyPDF2
from docx import Document


class DocumentProcessor:
    """Process logistics documents and extract text"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        """
        Initialize document processor
        
        Args:
            chunk_size: Target size for text chunks (characters)
            chunk_overlap: Overlap between chunks for context preservation
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from document based on file type
        
        Args:
            file_path: Path to document file
            
        Returns:
            Extracted text content
        """
        file_path = Path(file_path)
        ext = file_path.suffix.lower()
        
        if ext == '.pdf':
            return self._extract_from_pdf(file_path)
        elif ext == '.docx':
            return self._extract_from_docx(file_path)
        elif ext == '.txt':
            return self._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        text = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        
        return '\n\n'.join(text)
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)
        
        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    text.append(row_text)
        
        return '\n\n'.join(text)
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            return file.read()
    
    def chunk_text(self, text: str) -> List[Dict[str, any]]:
        """
        Intelligently chunk text for better retrieval
        
        Strategy:
        1. Split by paragraphs/sections first
        2. Preserve context with overlap
        3. Keep semantic units together
        
        Args:
            text: Full document text
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        # Clean text
        text = self._clean_text(text)
        
        # Split into paragraphs first
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for para in paragraphs:
            # If adding this paragraph exceeds chunk size, save current chunk
            if len(current_chunk) + len(para) > self.chunk_size and current_chunk:
                chunks.append({
                    "text": current_chunk.strip(),
                    "index": chunk_index,
                    "length": len(current_chunk)
                })
                
                # Start new chunk with overlap
                # Take last N characters for context
                overlap_text = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else current_chunk
                current_chunk = overlap_text + "\n\n" + para
                chunk_index += 1
            else:
                # Add to current chunk
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
        
        # Add final chunk
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "index": chunk_index,
                "length": len(current_chunk)
            })
        
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Restore paragraph breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Remove special characters that might interfere
        text = text.replace('\x00', '')
        
        return text.strip()
    
    def extract_key_sections(self, text: str) -> Dict[str, str]:
        """
        Extract common logistics document sections
        
        Looks for patterns like:
        - Shipper/Consignee information
        - Rates and charges
        - Pickup/Delivery details
        - Equipment information
        """
        sections = {}
        
        # Pattern matching for common sections
        patterns = {
            'shipper': r'shipper[:\s]+(.*?)(?=consignee|$)',
            'consignee': r'consignee[:\s]+(.*?)(?=carrier|rate|$)',
            'rate': r'rate[:\s]+\$?([\d,]+\.?\d*)',
            'pickup': r'pickup[:\s]+(.*?)(?=delivery|$)',
            'delivery': r'delivery[:\s]+(.*?)(?=equipment|$)',
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, text.lower(), re.IGNORECASE | re.DOTALL)
            if match:
                sections[key] = match.group(1).strip()[:200]  # Limit length
        
        return sections
