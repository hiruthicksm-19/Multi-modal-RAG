class TextChunker:
    def __init__(self, chunk_size=6000, overlap=500):
        """
        Initialize text chunker
        
        Args:
            chunk_size: Maximum characters per chunk (keeping under 8000 byte limit)
            overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text, metadata=None):
        """
        Split text into chunks with overlap
        
        Returns:
            List of dicts with 'content' and 'metadata'
        """
        if not text or len(text) == 0:
            return []
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for paragraph break
                last_para = chunk_text.rfind('\n\n')
                if last_para > self.chunk_size * 0.5:
                    end = start + last_para
                    chunk_text = text[start:end]
                else:
                    # Look for sentence break
                    last_period = max(
                        chunk_text.rfind('. '),
                        chunk_text.rfind('.\n'),
                        chunk_text.rfind('! '),
                        chunk_text.rfind('? ')
                    )
                    if last_period > self.chunk_size * 0.5:
                        end = start + last_period + 1
                        chunk_text = text[start:end]
            
            chunk_metadata = metadata.copy() if metadata else {}
            chunk_metadata['chunk_index'] = chunk_index
            chunk_metadata['start_char'] = start
            chunk_metadata['end_char'] = end
            
            chunks.append({
                'content': chunk_text.strip(),
                'metadata': chunk_metadata
            })
            
            # Move start position with overlap
            start = end - self.overlap
            chunk_index += 1
        
        return chunks
