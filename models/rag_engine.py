import os
from typing import List, Dict, Any, Optional
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.embeddings import FastEmbedEmbeddings

class RAGEngine:
    """
    Retrieval-Augmented Generation Engine specialized for Diet and Food Science.
    Uses LangChain with ChromaDB for vector storage and FastEmbed for embeddings.
    """
    
    def __init__(self, persistence_path: str = "./data/chroma_db"):
        """
        Initialize the RAG Engine.
        
        Args:
            persistence_path: Path to store the vector database
        """
        # Ensure directory exists
        os.makedirs(persistence_path, exist_ok=True)
        
        # Initialize embedding model
        self.embedding_model = FastEmbedEmbeddings(
            model_name="BAAI/bge-small-en-v1.5",
            cache_dir="./data/fastembed_cache"
        )
        
        # Initialize Chroma vector store
        self.vector_store = Chroma(
            collection_name="diet_science_knowledge",
            embedding_function=self.embedding_model,
            persist_directory=persistence_path
        )
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
    def ingest_text(self, text: str, metadata: Dict[str, Any], source_id: str) -> bool:
        """
        Ingest a text document into the knowledge base.
        
        Args:
            text: The content text
            metadata: Metadata about the content (e.g., source, topic)
            source_id: Unique identifier for the source
            
        Returns:
            True if successful
        """
        try:
            # Create document
            metadata['source_id'] = source_id
            doc = Document(page_content=text, metadata=metadata)
            
            # Split text
            splits = self.text_splitter.split_documents([doc])
            
            # Add to vector store
            self.vector_store.add_documents(documents=splits)
            return True
        except Exception as e:
            print(f"Error ingesting text: {e}")
            return False
            
    def query(self, query_text: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query_text: The user's question or query
            n_results: Number of results to return
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            # Query vector store
            results = self.vector_store.similarity_search_with_score(
                query=query_text,
                k=n_results
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    'content': doc.page_content,
                    'metadata': doc.metadata,
                    'distance': score  # Chroma returns distance/score depending on config, usually distance for default
                })
            
            return formatted_results
        except Exception as e:
            print(f"Error querying RAG engine: {e}")
            return []

    def get_stats(self) -> Dict[str, int]:
        """Get statistics about the knowledge base"""
        # Chroma client is accessible via vector_store._client if needed, 
        # but standard LangChain interface doesn't expose count directly easily without accessing private members or underlying client.
        # We can try to access the collection directly.
        try:
            return {
                "count": self.vector_store._collection.count()
            }
        except:
            return {"count": -1}
