"""RAG (Retrieval Augmented Generation) engine using ChromaDB and Gemini."""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import google.generativeai as genai
from pathlib import Path
import hashlib
import json

from src.config import Config


class RAGEngine:
    """RAG engine for storing and retrieving contextual information."""
    
    def __init__(self, persist_directory: Optional[Path] = None):
        """
        Initialize RAG engine.
        
        Args:
            persist_directory: Directory to persist vector database
        """
        if persist_directory is None:
            persist_directory = Config.DATA_DIR / "chroma_db"
        
        persist_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB
        self.client = chromadb.Client(Settings(
            persist_directory=str(persist_directory),
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name="person_knowledge")
        except:
            self.collection = self.client.create_collection(
                name="person_knowledge",
                metadata={"description": "Knowledge base for meeting participants"}
            )
        
        # Initialize Gemini for embeddings and generation
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def add_documents(self, person_name: str, documents: List[Dict[str, str]]):
        """
        Add documents to the knowledge base.
        
        Args:
            person_name: Name of the person these documents relate to
            documents: List of document dictionaries with 'text', 'source', 'type' keys
        """
        for i, doc in enumerate(documents):
            # Create unique ID
            doc_id = self._generate_doc_id(person_name, doc['source'], i)
            
            # Prepare metadata
            metadata = {
                'person': person_name,
                'source': doc.get('source', 'unknown'),
                'type': doc.get('type', 'general'),
                'timestamp': doc.get('timestamp', '')
            }
            
            # Add to collection
            try:
                self.collection.add(
                    documents=[doc['text']],
                    metadatas=[metadata],
                    ids=[doc_id]
                )
                print(f"Added document: {doc_id[:20]}...")
            except Exception as e:
                print(f"Error adding document: {e}")
    
    def add_web_content(self, person_name: str, web_data: Dict[str, any]):
        """
        Add web scraping results to knowledge base.
        
        Args:
            person_name: Person's name
            web_data: Dictionary from web scraper
        """
        documents = []
        
        # Add title and description
        if web_data.get('title'):
            documents.append({
                'text': f"Title: {web_data['title']}",
                'source': web_data.get('url', 'web'),
                'type': 'title'
            })
        
        if web_data.get('description'):
            documents.append({
                'text': f"Description: {web_data['description']}",
                'source': web_data.get('url', 'web'),
                'type': 'description'
            })
        
        # Add main content in chunks
        if web_data.get('text_content'):
            content = web_data['text_content']
            # Split into chunks of ~500 chars
            chunk_size = 500
            for i in range(0, len(content), chunk_size):
                chunk = content[i:i+chunk_size]
                documents.append({
                    'text': chunk,
                    'source': web_data.get('url', 'web'),
                    'type': 'content'
                })
        
        # Add headings
        if web_data.get('headings'):
            documents.append({
                'text': "Key topics: " + ", ".join(web_data['headings']),
                'source': web_data.get('url', 'web'),
                'type': 'headings'
            })
        
        self.add_documents(person_name, documents)
    
    def add_linkedin_profile(self, profile_data: Dict[str, any]):
        """
        Add LinkedIn profile data to knowledge base.
        
        Args:
            profile_data: Dictionary from LinkedIn scraper
        """
        person_name = profile_data.get('name', 'Unknown')
        documents = []
        
        # Add headline
        if profile_data.get('headline'):
            documents.append({
                'text': f"Professional headline: {profile_data['headline']}",
                'source': profile_data.get('url', 'linkedin'),
                'type': 'headline'
            })
        
        # Add location
        if profile_data.get('location'):
            documents.append({
                'text': f"Location: {profile_data['location']}",
                'source': profile_data.get('url', 'linkedin'),
                'type': 'location'
            })
        
        # Add about section
        if profile_data.get('about'):
            documents.append({
                'text': f"About: {profile_data['about']}",
                'source': profile_data.get('url', 'linkedin'),
                'type': 'about'
            })
        
        # Add experience
        if profile_data.get('experience'):
            for exp in profile_data['experience']:
                documents.append({
                    'text': f"Work experience: {exp}",
                    'source': profile_data.get('url', 'linkedin'),
                    'type': 'experience'
                })
        
        # Add education
        if profile_data.get('education'):
            for edu in profile_data['education']:
                documents.append({
                    'text': f"Education: {edu}",
                    'source': profile_data.get('url', 'linkedin'),
                    'type': 'education'
                })
        
        # Add skills
        if profile_data.get('skills'):
            documents.append({
                'text': f"Skills: {', '.join(profile_data['skills'])}",
                'source': profile_data.get('url', 'linkedin'),
                'type': 'skills'
            })
        
        self.add_documents(person_name, documents)
    
    def query(self, person_name: str, query: str, n_results: int = 5) -> List[Dict[str, any]]:
        """
        Query the knowledge base for relevant information.
        
        Args:
            person_name: Name of person to query about
            query: Query string
            n_results: Number of results to return
            
        Returns:
            List of relevant documents
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"person": person_name}
            )
            
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    documents.append({
                        'text': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results.get('distances') else 0
                    })
            
            return documents
            
        except Exception as e:
            print(f"Error querying knowledge base: {e}")
            return []
    
    def get_context_for_conversation(self, person_name: str, recent_topics: List[str] = None) -> str:
        """
        Get relevant context for conversation suggestions.
        
        Args:
            person_name: Person's name
            recent_topics: List of recent conversation topics
            
        Returns:
            Formatted context string
        """
        # Build query from recent topics
        if recent_topics:
            query = " ".join(recent_topics[-3:])  # Last 3 topics
        else:
            query = f"Information about {person_name}"
        
        # Retrieve relevant documents
        results = self.query(person_name, query, n_results=10)
        
        if not results:
            return f"No detailed information available about {person_name}."
        
        # Format context
        context_parts = [f"Relevant information about {person_name}:"]
        
        for doc in results:
            text = doc['text']
            source_type = doc['metadata'].get('type', 'general')
            context_parts.append(f"- [{source_type}] {text}")
        
        return "\n".join(context_parts)
    
    def generate_profile_summary(self, person_name: str) -> str:
        """
        Generate a comprehensive profile summary using RAG.
        
        Args:
            person_name: Person's name
            
        Returns:
            AI-generated profile summary
        """
        # Get all information about the person
        all_docs = self.query(person_name, person_name, n_results=20)
        
        if not all_docs:
            return f"No information available about {person_name}."
        
        # Combine all documents
        combined_info = "\n".join([doc['text'] for doc in all_docs])
        
        # Generate summary with Gemini
        prompt = f"""Based on the following information, create a concise professional profile summary:

{combined_info}

Provide a 3-4 sentence summary highlighting:
1. Current role and expertise
2. Key background/experience
3. Notable skills or achievements
4. Communication style or interests (if available)

Summary:"""
        
        try:
            response = self.model.generate_content(prompt)
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Error generating summary: {e}")
        
        return combined_info[:500]  # Fallback to first 500 chars
    
    def delete_person_data(self, person_name: str):
        """
        Delete all data for a person.
        
        Args:
            person_name: Person's name
        """
        try:
            # Get all IDs for this person
            results = self.collection.get(where={"person": person_name})
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                print(f"Deleted {len(results['ids'])} documents for {person_name}")
        except Exception as e:
            print(f"Error deleting person data: {e}")
    
    def _generate_doc_id(self, person_name: str, source: str, index: int) -> str:
        """Generate unique document ID."""
        content = f"{person_name}_{source}_{index}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get_all_persons(self) -> List[str]:
        """Get list of all persons in the knowledge base."""
        try:
            all_data = self.collection.get()
            if all_data['metadatas']:
                persons = set(meta.get('person', '') for meta in all_data['metadatas'])
                return sorted([p for p in persons if p])
            return []
        except Exception as e:
            print(f"Error getting persons: {e}")
            return []
