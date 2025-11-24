from mistralai.client import MistralClient
from config import Config
from database import AstraDBHandler
from ocr_processor import TesseractOCR
from document_processor import DocumentProcessor
from chunker import TextChunker
import uuid

class MultimodalRAG:
    def __init__(self):
        self.mistral_client = MistralClient(api_key=Config.MISTRAL_API_KEY)
        self.db = AstraDBHandler()
        self.ocr = TesseractOCR()
        self.doc_processor = DocumentProcessor(self.ocr)
        self.chunker = TextChunker(chunk_size=6000, overlap=500)
    
    def process_document(self, file_path, metadata=None, clear_existing=True):
        """Process a document containing text, images, and tables"""
        
        # Clear existing documents if requested
        if clear_existing:
            print("Clearing existing documents from database...")
            self.db.clear_all_documents()
        
        extracted_content = self.doc_processor.process_document(file_path)
        
        if not extracted_content or not extracted_content.strip():
            raise ValueError("No content extracted from document. Please check if Tesseract OCR is properly installed.")
        
        metadata = metadata or {}
        metadata['filename'] = file_path
        
        # Chunk the document into smaller pieces
        chunks = self.chunker.chunk_text(extracted_content, metadata)
        
        if not chunks:
            # If no chunks created, store the whole content
            chunk_id = uuid.uuid4()
            embedding = self._get_embedding(extracted_content)
            self.db.store_document(
                chunk_id, 
                extracted_content, 
                'multimodal', 
                metadata, 
                embedding
            )
            print(f"Stored 1 document in database")
            return str(chunk_id)
        
        doc_ids = []
        for chunk in chunks:
            chunk_id = uuid.uuid4()
            embedding = self._get_embedding(chunk['content'])
            self.db.store_document(
                chunk_id, 
                chunk['content'], 
                'multimodal', 
                chunk['metadata'], 
                embedding
            )
            doc_ids.append(str(chunk_id))
        
        print(f"Stored {len(doc_ids)} chunks in database")
        return doc_ids[0]  # Return first chunk ID
    
    def _get_embedding(self, text):
        # Truncate if text is too long for embedding model
        max_length = 8000
        if len(text) > max_length:
            text = text[:max_length]
        
        if not text.strip():
            # Return zero vector for empty text
            return [0.0] * 1024
        
        response = self.mistral_client.embeddings(
            model="mistral-embed",
            input=[text]
        )
        return response.data[0].embedding
    
    def query(self, question):
        query_embedding = self._get_embedding(question)
        relevant_docs = self.db.search_documents(query_embedding, limit=5)
        
        # Combine relevant chunks
        context_parts = []
        for doc in relevant_docs:
            content = doc.get('content', '')
            if content:
                context_parts.append(content)
        
        context = "\n\n---\n\n".join(context_parts)
        
        prompt = f"""Based on the following context from the documents, answer the question in a clear, well-structured format.

Use the following formatting guidelines:
- Use **bold** for key terms and important points
- Use bullet points (•) for lists
- Use numbered lists for sequential information
- Break down complex answers into sections
- Be concise but comprehensive

Context:
{context}

Question: {question}

Answer:"""
        
        response = self.mistral_client.chat(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.choices[0].message.content
