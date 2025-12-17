"""
Nutridine AI Health Advisor - Nigerian Food Database & Vector DB
Manages local food database ingestion and vector search
"""

import os
import json
import logging
import shutil
import warnings
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field

# Fix NumPy compatibility
os.environ["NUMPY_EXPERIMENTAL_ARRAY_FUNCTION"] = "0"
try:
    import warnings
    warnings.filterwarnings('ignore', category=UserWarning, module='torch')
except ImportError:
    pass

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    TORCH_AVAILABLE = False
    print("Warning: Torch not available. Vector DB features will be limited or disabled.")

import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ============================================================================
# LOGGING SETUP
# ============================================================================

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


# ============================================================================
# CONFIGURATION
# ============================================================================

VECTOR_DB_DIR = Path("./data/vector_db")
CACHE_DIR = Path("./data/cache")

# Create directories
for dir_path in [VECTOR_DB_DIR, CACHE_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class NutritionDocument:
    """Structured nutrition document for vector storage"""
    doc_id: str
    source: str
    title: str
    content: str
    category: str
    timestamp: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'doc_id': self.doc_id,
            'source': self.source,
            'title': self.title,
            'content': self.content,
            'category': self.category,
            'timestamp': self.timestamp,
            'metadata': self.metadata
        }


# ============================================================================
# VECTOR DATABASE
# ============================================================================

class NutritionVectorDB:
    """Vector database for Nigerian nutrition knowledge"""
    
    def __init__(self, persist_directory: str = str(VECTOR_DB_DIR)):
        self.persist_directory = persist_directory
        self.collection_name = "nutridine_nutrition_knowledge"
        self.client: Optional[chromadb.PersistentClient] = None
        self.collection: Optional[chromadb.Collection] = None
        self.embedder: Optional[HuggingFaceEmbeddings] = None
    
    def initialize_db(self, delete_existing: bool = False) -> chromadb.Collection:
        """Initialize ChromaDB with nutrition knowledge collection"""
        
        if os.path.exists(self.persist_directory) and delete_existing:
            shutil.rmtree(self.persist_directory)
            logger.info(f"Deleted existing database at: {self.persist_directory}")
        
        os.makedirs(self.persist_directory, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
            logger.info(f"Retrieved existing collection: {self.collection_name}")
        except Exception:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={
                    "hnsw:space": "cosine",
                    "hnsw:batch_size": 10000,
                    "description": "Nutridine Nigerian nutrition knowledge base"
                }
            )
            logger.info(f"Created new collection: {self.collection_name}")
        
        return self.collection
    
    def _get_embedder(self):
        """Get or create embedder using ChromaDB's default (fastembed)"""
        if self.embedder is None:
            try:
                # Set fastembed cache to existing location
                import fastembed
                cache_dir = Path(__file__).parent / "data" / "fastembed_cache"
                if cache_dir.exists():
                    os.environ["FASTEMBED_CACHE_PATH"] = str(cache_dir)
                
                # Use ChromaDB's default embedding function
                from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
                self.embedder = DefaultEmbeddingFunction()
                logger.info("Using ChromaDB default embedding function (fastembed)")
            except Exception as e:
                logger.warning(f"Could not initialize embedder: {e}")
                self.embedder = None
        return self.embedder
    
    def embed_documents_direct(self, documents: List[str]) -> List[List[float]]:
        """Embed documents using ChromaDB's embedding function"""
        embedder = self._get_embedder()
        if embedder:
            return embedder(documents)
        return []
    
    def embed_query_direct(self, query: str) -> List[float]:
        """Embed a single query"""
        embedder = self._get_embedder()
        if embedder:
            result = embedder([query])
            return result[0] if result else []
        return []
    
    def chunk_document(self, document: NutritionDocument, 
                      chunk_size: int = 1000, 
                      chunk_overlap: int = 200) -> List[str]:
        """Chunk document content for embedding"""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        # Add metadata to beginning of content for better retrieval
        enhanced_content = f"Title: {document.title}\nCategory: {document.category}\nSource: {document.source}\n\n{document.content}"
        
        chunks = splitter.split_text(enhanced_content)
        logger.debug(f"Split document '{document.title}' into {len(chunks)} chunks")
        return chunks
    
    def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """Embed document chunks using ChromaDB's embedding function"""
        embedder = self._get_embedder()
        if embedder:
            return embedder(documents)
        return []
    
    def insert_documents(self, documents: List[NutritionDocument]):
        """
        Insert documents into vector database.
        
        Args:
            documents: List of NutritionDocument objects
        """
        if not self.collection:
            self.initialize_db()
        
        next_id = self.collection.count()
        total_chunks = 0
        
        for doc in documents:
            # Chunk the document
            chunks = self.chunk_document(doc)
            
            # Embed chunks
            embeddings = self.embed_documents(chunks)
            
            # Prepare IDs and metadata
            chunk_ids = [f"doc_{next_id + i}" for i in range(len(chunks))]
            
            # Clean metadata - convert any lists to strings
            clean_metadata = {}
            for key, value in doc.metadata.items():
                if isinstance(value, list):
                    clean_metadata[key] = ', '.join(str(v) for v in value) if value else 'none'
                elif value is None:
                    clean_metadata[key] = 'none'
                else:
                    clean_metadata[key] = value
            
            metadatas = [{
                'doc_id': doc.doc_id,
                'source': doc.source,
                'title': doc.title,
                'category': doc.category,
                'timestamp': doc.timestamp,
                'chunk_index': i,
                **clean_metadata
            } for i in range(len(chunks))]
            
            # Insert into database
            self.collection.add(
                embeddings=embeddings,
                ids=chunk_ids,
                documents=chunks,
                metadatas=metadatas
            )
            
            next_id += len(chunks)
            total_chunks += len(chunks)
            
            logger.info(f"Inserted document: {doc.title} ({len(chunks)} chunks)")
        
        logger.info(f"Total chunks inserted: {total_chunks}")
        logger.info(f"Total documents in collection: {self.collection.count()}")
    
    def query(self, query_text: str, n_results: int = 5, 
             category_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query the vector database.
        
        Args:
            query_text: Query string
            n_results: Number of results to return
            category_filter: Optional category to filter by
        
        Returns:
            List of relevant documents
        """
        if not self.collection:
            self.initialize_db()
        
        embedder = self._get_embedder()
        if not embedder:
            logger.warning("No embedder available, returning empty results")
            return []
        
        # Use ChromaDB's embedding function directly
        query_embeddings = embedder([query_text])
        query_embedding = query_embeddings[0] if query_embeddings else []
        
        # Build filter
        where_filter = {}
        if category_filter:
            where_filter['category'] = category_filter
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter if where_filter else None
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                formatted_results.append({
                    'content': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'distance': results['distances'][0][i] if results['distances'] else None
                })
        
        return formatted_results


# ============================================================================
# NIGERIAN FOOD DATABASE INGESTION
# ============================================================================

class NigerianFoodIngester:
    """Ingests Nigerian food data into vector database"""
    
    def __init__(self):
        self.vector_db = NutritionVectorDB()
    
    def ingest_nigerian_food_database(self, csv_path: Optional[Path] = None):
        """
        Ingest Nigerian food database from CSV file.
        
        Args:
            csv_path: Path to the Nigerian food CSV file
        """
        if csv_path is None:
            csv_path = Path(__file__).parent / "data" / "nigerian_food_csv.txt"
        
        if not csv_path.exists():
            logger.error(f"Nigerian food database not found: {csv_path}")
            return
        
        logger.info(f"Ingesting Nigerian food database from: {csv_path}")
        
        # Parse CSV file
        documents = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Skip header
        for line in lines[1:]:
            parts = line.strip().split(',')
            if len(parts) >= 5:
                category = parts[0].strip()
                dish_name = parts[1].strip()
                ingredients = parts[2].strip().strip('"')
                regional = parts[3].strip()
                serving_context = parts[4].strip()
                
                # Build rich content for embedding
                content = f"""Nigerian Dish: {dish_name}

Category: {category}
Primary Ingredients: {ingredients}
Regional Association: {regional}
Typical Serving Context: {serving_context}

This is a traditional Nigerian {category.lower().replace('_', ' ')} dish. 
{dish_name} is commonly associated with {regional} cuisine and is typically served for {serving_context.lower()}.
The main ingredients include {ingredients}."""

                # Create document
                doc = NutritionDocument(
                    doc_id=f"nigerian_food_{hash(dish_name) % 10**8}",
                    source="Nigerian Food Database",
                    title=dish_name,
                    content=content,
                    category="nigerian_cuisine",
                    timestamp=datetime.utcnow().isoformat(),
                    metadata={
                        'food_category': category,
                        'dish_name': dish_name,
                        'ingredients': ingredients,
                        'regional_association': regional,
                        'serving_context': serving_context,
                        'cuisine_type': 'Nigerian',
                        'data_source': 'nigerian_food_csv'
                    }
                )
                documents.append(doc)
        
        if documents:
            # Initialize DB if needed
            if not self.vector_db.collection:
                self.vector_db.initialize_db()
            
            # Insert all documents
            self.vector_db.insert_documents(documents)
            logger.info(f"Successfully ingested {len(documents)} Nigerian dishes into vector database")
        else:
            logger.warning("No Nigerian dishes found in CSV file")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function - ingest Nigerian food database"""
    
    ingester = NigerianFoodIngester()
    
    # Initialize vector database
    ingester.vector_db.initialize_db(delete_existing=False)
    
    # Ingest Nigerian food database
    ingester.ingest_nigerian_food_database()
    
    # Test query
    logger.info("\n" + "="*80)
    logger.info("Testing vector database query...")
    test_queries = [
        "What Nigerian dishes are good for muscle building?",
        "Low carb Nigerian foods"
    ]
    
    for query in test_queries:
        logger.info(f"\nQuery: {query}")
        results = ingester.vector_db.query(query, n_results=3)
        
        for i, result in enumerate(results, 1):
            print(f"\nResult {i}:")
            print(f"Title: {result['metadata'].get('title')}")
            print(f"Category: {result['metadata'].get('food_category')}")
            print(f"Content preview: {result['content'][:150]}...")
    
    logger.info("\n" + "="*80)
    logger.info("Data ingestion complete!")


if __name__ == "__main__":
    main()