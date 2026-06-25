"""
Mock database for testing when MongoDB Atlas is not available
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
from bson import ObjectId
import json
import os

class MockCollection:
    def __init__(self, name: str):
        self.name = name
        self.data_file = f"mock_data_{name}.json"
        self.data = self._load_data()
    
    def _load_data(self) -> List[Dict]:
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    def _save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, default=str)
    
    async def find_one(self, query: Dict) -> Optional[Dict]:
        for doc in self.data:
            if self._match_query(doc, query):
                return doc
        return None
    
    async def insert_one(self, document: Dict) -> Any:
        doc = document.copy()
        doc["_id"] = str(ObjectId())
        self.data.append(doc)
        self._save_data()
        
        class InsertResult:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        
        return InsertResult(doc["_id"])
    
    async def insert_many(self, documents: List[Dict]) -> Any:
        for doc in documents:
            doc["_id"] = str(ObjectId())
            self.data.append(doc)
        self._save_data()
        
        class InsertResult:
            def __init__(self, inserted_ids):
                self.inserted_ids = inserted_ids
        
        return InsertResult([doc["_id"] for doc in documents])
    
    async def update_one(self, query: Dict, update: Dict) -> Any:
        for doc in self.data:
            if self._match_query(doc, query):
                if "$set" in update:
                    doc.update(update["$set"])
                if "$inc" in update:
                    for key, value in update["$inc"].items():
                        doc[key] = doc.get(key, 0) + value
                self._save_data()
                break
        
        class UpdateResult:
            def __init__(self):
                self.modified_count = 1
        
        return UpdateResult()
    
    def find(self, query: Dict = None):
        class Cursor:
            def __init__(self, data, query):
                self.data = data
                self.query = query or {}
            
            def sort(self, *args):
                return self
            
            def limit(self, count):
                return self
            
            async def to_list(self, length=None):
                results = []
                for doc in self.data:
                    if not self.query or self._match_query(doc, self.query):
                        results.append(doc)
                return results[:length] if length else results
            
            def _match_query(self, doc, query):
                for key, value in query.items():
                    if key not in doc or doc[key] != value:
                        return False
                return True
        
        return Cursor(self.data, query)
    
    def _match_query(self, doc: Dict, query: Dict) -> bool:
        for key, value in query.items():
            if key == "_id":
                if str(doc.get(key)) != str(value):
                    return False
            elif key not in doc or doc[key] != value:
                return False
        return True

class MockDatabase:
    def __init__(self):
        self.collections = {}
    
    def __getattr__(self, name):
        if name not in self.collections:
            self.collections[name] = MockCollection(name)
        return self.collections[name]

# Global mock database instance
mock_db = MockDatabase()

async def get_mock_database():
    return mock_db