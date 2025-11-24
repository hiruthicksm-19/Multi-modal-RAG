from PIL import Image
import fitz  # PyMuPDF
from pathlib import Path
import io

class DocumentProcessor:
    def __init__(self, ocr_processor):
        self.ocr = ocr_processor
    
    def process_document(self, file_path):
        """Process a document and extract all content (text, images, tables)"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return self._process_pdf(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            return self._process_image(file_path)
        elif file_ext in ['.txt', '.md']:
            return self._process_text(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self._process_word(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def _process_pdf(self, pdf_path):
        """Extract text and images from PDF"""
        doc = fitz.open(pdf_path)
        all_content = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Extract text
            text = page.get_text()
            if text.strip():
                all_content.append({
                    'type': 'text',
                    'content': text,
                    'page': page_num + 1
                })
            
            # Extract images
            image_list = page.get_images()
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Save image temporarily
                temp_img_path = f"temp_img_{page_num}_{img_index}.png"
                with open(temp_img_path, 'wb') as f:
                    f.write(image_bytes)
                
                # Use OCR to extract text/tables from image
                try:
                    ocr_text = self.ocr.extract_from_image(temp_img_path)
                    all_content.append({
                        'type': 'image',
                        'content': ocr_text,
                        'page': page_num + 1,
                        'image_index': img_index
                    })
                finally:
                    # Clean up temp file
                    import os
                    if os.path.exists(temp_img_path):
                        os.remove(temp_img_path)
        
        doc.close()
        
        # Combine all content
        combined = "\n\n".join([
            f"[Page {item['page']}] [{item['type'].upper()}]\n{item['content']}"
            for item in all_content
        ])
        
        return combined
    
    def _process_image(self, image_path):
        """Process a single image file"""
        return self.ocr.extract_from_image(image_path)
    
    def _process_text(self, text_path):
        """Read plain text file"""
        with open(text_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _process_word(self, word_path):
        """Extract text from Word document"""
        try:
            from docx import Document
            doc = Document(word_path)
            
            all_content = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    all_content.append(para.text)
            
            # Extract tables
            for table_idx, table in enumerate(doc.tables):
                table_text = f"\n[Table {table_idx + 1}]\n"
                for row in table.rows:
                    row_text = " | ".join([cell.text.strip() for cell in row.cells])
                    table_text += row_text + "\n"
                all_content.append(table_text)
            
            return "\n\n".join(all_content)
        except ImportError:
            return "[Error: python-docx not installed. Run: pip install python-docx]"
        except Exception as e:
            return f"[Error processing Word document: {str(e)}]"
