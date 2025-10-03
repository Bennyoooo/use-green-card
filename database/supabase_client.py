"""
Supabase database client and helper functions
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from supabase import create_client
import config

class SupabaseDB:
    """Wrapper for Supabase database operations"""

    def __init__(self):
        if not config.SUPABASE_URL or not config.SUPABASE_KEY:
            raise ValueError("Supabase credentials not found in environment variables")

        # Create client with URL and key
        self.client = create_client(
            supabase_url=config.SUPABASE_URL,
            supabase_key=config.SUPABASE_KEY
        )

    # User operations
    def create_user(self, email: str, full_name: str) -> Dict:
        """Create a new user"""
        data = {
            "email": email,
            "full_name": full_name
        }
        result = self.client.table("users").insert(data).execute()

        # Create associated user profile
        if result.data:
            user_id = result.data[0]["id"]
            self.client.table("user_profiles").insert({"user_id": user_id}).execute()

        return result.data[0] if result.data else {}

    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        result = self.client.table("users").select("*").eq("email", email).execute()
        return result.data[0] if result.data else None

    def get_or_create_user(self, email: str, full_name: str = "") -> Dict:
        """Get existing user or create new one"""
        user = self.get_user_by_email(email)
        if user:
            return user
        return self.create_user(email, full_name)

    # Document operations
    def create_document(self, user_id: str, document_type: str,
                       file_name: str, file_path: str = None,
                       parsed_data: Dict = None) -> Dict:
        """Create a new document record"""
        data = {
            "user_id": user_id,
            "document_type": document_type,
            "file_name": file_name,
            "file_path": file_path,
            "parsed_data": json.dumps(parsed_data) if parsed_data else None,
            "status": "uploaded"
        }
        result = self.client.table("documents").insert(data).execute()
        return result.data[0] if result.data else {}

    def update_document(self, document_id: str, updates: Dict) -> Dict:
        """Update document fields"""
        if "parsed_data" in updates and isinstance(updates["parsed_data"], dict):
            updates["parsed_data"] = json.dumps(updates["parsed_data"])

        result = self.client.table("documents").update(updates).eq("id", document_id).execute()
        return result.data[0] if result.data else {}

    def get_user_documents(self, user_id: str, document_type: str = None) -> List[Dict]:
        """Get all documents for a user, optionally filtered by type"""
        query = self.client.table("documents").select("*").eq("user_id", user_id)

        if document_type:
            query = query.eq("document_type", document_type)

        result = query.execute()
        return result.data

    def delete_document(self, document_id: str) -> bool:
        """Delete a document"""
        try:
            self.client.table("documents").delete().eq("id", document_id).execute()
            return True
        except Exception:
            return False

    # Evidence operations
    def create_evidence(self, user_id: str, document_id: str,
                       category: str, title: str, description: str,
                       niw_prong: int = None, **kwargs) -> Dict:
        """Create an evidence item"""
        data = {
            "user_id": user_id,
            "document_id": document_id,
            "category": category,
            "title": title,
            "description": description,
            "niw_prong": niw_prong,
            **kwargs
        }
        result = self.client.table("evidence_items").insert(data).execute()
        return result.data[0] if result.data else {}

    def get_user_evidence(self, user_id: str, niw_prong: int = None) -> List[Dict]:
        """Get all evidence for a user, optionally filtered by prong"""
        query = self.client.table("evidence_items").select("*").eq("user_id", user_id)

        if niw_prong:
            query = query.eq("niw_prong", niw_prong)

        result = query.execute()
        return result.data

    # Vector embeddings operations
    def insert_embedding(self, document_id: str, chunk_text: str,
                        embedding: List[float], chunk_index: int = 0,
                        metadata: Dict = None) -> Dict:
        """Insert a document chunk with its embedding"""
        data = {
            "document_id": document_id,
            "chunk_text": chunk_text,
            "chunk_index": chunk_index,
            "embedding": embedding,
            "metadata": json.dumps(metadata) if metadata else None
        }
        result = self.client.table("document_embeddings").insert(data).execute()
        return result.data[0] if result.data else {}

    def similarity_search(self, query_embedding: List[float], limit: int = 5,
                         document_id: str = None) -> List[Dict]:
        """Perform vector similarity search"""
        # Note: This uses Supabase's RPC for vector similarity
        # You'll need to create a custom SQL function in Supabase
        params = {
            "query_embedding": query_embedding,
            "match_count": limit
        }

        if document_id:
            params["filter_document_id"] = document_id

        result = self.client.rpc("match_documents", params).execute()
        return result.data

    # Referee operations
    def create_referee(self, user_id: str, name: str, **kwargs) -> Dict:
        """Create a referee record"""
        data = {
            "user_id": user_id,
            "name": name,
            **kwargs
        }
        result = self.client.table("referees").insert(data).execute()
        return result.data[0] if result.data else {}

    def update_referee(self, referee_id: str, updates: Dict) -> Dict:
        """Update referee information"""
        result = self.client.table("referees").update(updates).eq("id", referee_id).execute()
        return result.data[0] if result.data else {}

    def get_user_referees(self, user_id: str, status: str = None) -> List[Dict]:
        """Get all referees for a user"""
        query = self.client.table("referees").select("*").eq("user_id", user_id)

        if status:
            query = query.eq("status", status)

        result = query.order("priority_score", desc=True).execute()
        return result.data

    # Referee request operations
    def create_referee_request(self, referee_id: str, user_id: str,
                              email_subject: str, email_body: str) -> Dict:
        """Create a referee contact request"""
        data = {
            "referee_id": referee_id,
            "user_id": user_id,
            "email_subject": email_subject,
            "email_body": email_body,
            "status": "draft"
        }
        result = self.client.table("referee_requests").insert(data).execute()
        return result.data[0] if result.data else {}

    def update_referee_request(self, request_id: str, updates: Dict) -> Dict:
        """Update referee request"""
        result = self.client.table("referee_requests").update(updates).eq("id", request_id).execute()
        return result.data[0] if result.data else {}

    # Generated content operations
    def save_generated_content(self, user_id: str, content_type: str,
                              content: str, metadata: Dict = None,
                              version: int = 1) -> Dict:
        """Save generated content (petition letter, etc.)"""
        data = {
            "user_id": user_id,
            "content_type": content_type,
            "content": content,
            "version": version,
            "metadata": json.dumps(metadata) if metadata else None,
            "status": "draft"
        }
        result = self.client.table("generated_content").insert(data).execute()
        return result.data[0] if result.data else {}

    def get_latest_content(self, user_id: str, content_type: str) -> Optional[Dict]:
        """Get the latest version of generated content"""
        result = self.client.table("generated_content")\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("content_type", content_type)\
            .order("version", desc=True)\
            .limit(1)\
            .execute()

        return result.data[0] if result.data else None

    # User profile operations
    def update_user_profile(self, user_id: str, updates: Dict) -> Dict:
        """Update user profile"""
        # Convert dict/list fields to JSON strings
        json_fields = ["education_summary", "key_achievements", "niw_arguments", "research_interests"]
        for field in json_fields:
            if field in updates and not isinstance(updates[field], str):
                updates[field] = json.dumps(updates[field])

        result = self.client.table("user_profiles")\
            .update(updates)\
            .eq("user_id", user_id)\
            .execute()

        return result.data[0] if result.data else {}

    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile"""
        result = self.client.table("user_profiles")\
            .select("*")\
            .eq("user_id", user_id)\
            .execute()

        return result.data[0] if result.data else None


# Singleton instance
_db_instance = None

def get_db() -> SupabaseDB:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = SupabaseDB()
    return _db_instance
