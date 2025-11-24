from flask import Flask, render_template, request, jsonify
from config import Config
from rag_engine import MultimodalRAG
import os

app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

rag = MultimodalRAG()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    filepath = os.path.join(Config.UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    try:
        # Clear existing documents and process new one
        doc_id = rag.process_document(
            filepath, 
            metadata={'filename': file.filename},
            clear_existing=True
        )
        
        if not doc_id:
            return jsonify({'error': 'Failed to process document. No content extracted.'}), 500
        
        return jsonify({
            'success': True, 
            'doc_id': doc_id,
            'message': 'Previous documents cleared and new document uploaded successfully'
        })
    except Exception as e:
        import traceback
        print(f"Error processing document: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/query', methods=['POST'])
def query():
    data = request.json
    question = data.get('question')
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    try:
        answer = rag.query(question)
        return jsonify({'answer': answer})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
