# 🤖 Multimodal RAG Application

A production-ready Flask-based Retrieval-Augmented Generation (RAG) system that intelligently processes and answers questions about your documents - whether they're PDFs, Word files, images, or text files.

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

- 📄 **Multi-format Support**: PDF, DOCX, images (PNG/JPG), and text files
- 🔍 **Intelligent OCR**: Extract text from images and scanned documents using Tesseract
- 📊 **Table Extraction**: Automatically detect and extract tables from documents
- 🧠 **Smart Chunking**: Handles large documents by intelligently splitting content
- 🎯 **Semantic Search**: Vector-based similarity search for accurate context retrieval
- 💬 **Natural Language Q&A**: Ask questions in plain English, get formatted answers
- 🎨 **Clean UI**: Responsive web interface with markdown rendering

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Tesseract OCR
- Mistral AI API key
- AstraDB account

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/multimodal-rag-app.git
cd multimodal-rag-app
```

2. **Install Tesseract OCR**
   - **Windows**: Download from [Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Mac**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

3. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

5. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

6. **Set up AstraDB**
   - Create a database at [AstraDB](https://astra.datastax.com)
   - Create a vector-enabled collection named `rag_documents`
   - Set dimension: 1024, metric: cosine
   - Copy your API endpoint and token to `.env`

7. **Run the application**
```bash
python app.py
```

8. **Open browser**
   Navigate to `http://localhost:5000`

## 📖 Usage

1. **Upload a Document**
   - Click "Choose File" and select your document
   - Supported formats: PDF, DOCX, PNG, JPG, TXT, MD
   - Previous documents are automatically cleared

2. **Ask Questions**
   - Type your question in natural language
   - Press Enter or click "Ask"
   - Get formatted answers with tables, lists, and highlights

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **AI/ML**: Mistral AI (mistral-large-latest, mistral-embed)
- **OCR**: Tesseract OCR
- **Database**: AstraDB (Cassandra-based vector database)
- **Document Processing**: PyMuPDF, python-docx

## 📁 Project Structure

```
multimodal-rag-app/
├── app.py                 # Flask application
├── rag_engine.py          # RAG logic and orchestration
├── document_processor.py  # Document parsing
├── ocr_processor.py       # Tesseract OCR wrapper
├── database.py            # AstraDB integration
├── chunker.py             # Text chunking logic
├── config.py              # Configuration
├── templates/
│   └── index.html         # Web UI
└── requirements.txt       # Dependencies
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [Mistral AI](https://mistral.ai/) for the LLM and embeddings
- [DataStax AstraDB](https://astra.datastax.com/) for vector database
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for text extraction
