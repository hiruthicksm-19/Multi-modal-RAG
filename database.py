from astrapy import DataAPIClient
from config import Config
import json

class AstraDBHandler:
    def __init__(self):
        self.client = None
        self.collection = None
        self.connect()
    
    def connect(self):
        self.client = DataAPIClient(Config.ASTRA_DB_TOKEN)
        self.database = self.client.get_database_by_api_endpoint(
            Config.ASTRA_DB_API_ENDPOINT
        )
        
        collection_name = "rag_documents"
        
        # Get or create collection
        # Note: Vector-enabled collections must be created via AstraDB UI or Admin API
        # with dimension=1024 and metric=cosine
        try:
            self.collection = self.database.get_collection(collection_name)
        except Exception as e:
            print(f"Collection '{collection_name}' not found.")
            print("Please create a vector-enabled collection in AstraDB with:")
            print("  - Name: rag_documents")
            print("  - Vector dimension: 1024")
            print("  - Similarity metric: cosine")
            raise
    
    def store_document(self, doc_id, content, content_type, metadata, embedding):
        document = {
            "_id": str(doc_id),
            "content": content,
            "content_type": content_type,
            "metadata": metadata,
            "$vector": embedding
        }
        self.collection.insert_one(document)
    
    def search_documents(self, query_embedding, limit=5):
        results = self.collection.find(
            sort={"$vector": query_embedding},
            limit=limit,
            include_similarity=True
        )
        return list(results)
    
    def clear_all_documents(self):
        """Delete all documents from the collection"""
        try:
            self.collection.delete_many({})
            return True
        except Exception as e:
            print(f"Error clearing documents: {e}")
            return False
