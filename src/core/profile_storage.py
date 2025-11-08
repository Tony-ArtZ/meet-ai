"""
Persistent storage for user profiles using JSON files.
Profiles are stored in data/profiles/ with name as unique identifier.
"""

import json
import os
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime


class ProfileStorage:
    """Manages persistent storage of user profiles."""
    
    def __init__(self, data_dir: str = "data/profiles"):
        """
        Initialize profile storage.
        
        Args:
            data_dir: Directory to store profile JSON files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        print(f"Profile storage: {self.data_dir.absolute()}")
    
    def _normalize_name(self, name: str) -> str:
        """Convert name to valid filename."""
        # Remove special characters, replace spaces with underscores
        normalized = "".join(c if c.isalnum() or c in (' ', '-') else '' for c in name)
        normalized = normalized.strip().replace(' ', '_').lower()
        return normalized
    
    def _get_profile_path(self, name: str) -> Path:
        """Get file path for a profile."""
        normalized_name = self._normalize_name(name)
        return self.data_dir / f"{normalized_name}.json"
    
    def profile_exists(self, name: str) -> bool:
        """Check if profile already exists."""
        return self._get_profile_path(name).exists()
    
    def save_profile(self, profile_data: Dict) -> bool:
        """
        Save profile to JSON file.
        
        Args:
            profile_data: Dictionary containing profile information
            
        Returns:
            True if saved successfully
        """
        try:
            name = profile_data.get('name')
            if not name:
                print("❌ Cannot save profile without name")
                return False
            
            # Add metadata
            profile_data['last_updated'] = datetime.now().isoformat()
            if 'created_at' not in profile_data:
                profile_data['created_at'] = datetime.now().isoformat()
            
            # Save to file
            file_path = self._get_profile_path(name)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Profile saved: {file_path.name}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving profile: {e}")
            return False
    
    def load_profile(self, name: str) -> Optional[Dict]:
        """
        Load profile from JSON file.
        
        Args:
            name: Name of the person
            
        Returns:
            Profile dictionary or None if not found
        """
        try:
            file_path = self._get_profile_path(name)
            
            if not file_path.exists():
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                profile_data = json.load(f)
            
            print(f"📂 Profile loaded: {file_path.name}")
            return profile_data
            
        except Exception as e:
            print(f"❌ Error loading profile: {e}")
            return None
    
    def delete_profile(self, name: str) -> bool:
        """
        Delete a profile.
        
        Args:
            name: Name of the person
            
        Returns:
            True if deleted successfully
        """
        try:
            file_path = self._get_profile_path(name)
            
            if file_path.exists():
                file_path.unlink()
                print(f"🗑️ Profile deleted: {file_path.name}")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Error deleting profile: {e}")
            return False
    
    def list_all_profiles(self) -> List[str]:
        """
        List all saved profile names.
        
        Returns:
            List of profile names
        """
        try:
            profiles = []
            for file_path in self.data_dir.glob("*.json"):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'name' in data:
                            profiles.append(data['name'])
                except Exception:
                    continue
            
            return sorted(profiles)
            
        except Exception as e:
            print(f"❌ Error listing profiles: {e}")
            return []
    
    def get_profile_summary(self, name: str) -> Optional[Dict]:
        """
        Get a brief summary of a profile.
        
        Args:
            name: Name of the person
            
        Returns:
            Dictionary with summary info or None
        """
        profile = self.load_profile(name)
        if not profile:
            return None
        
        return {
            'name': profile.get('name'),
            'email': profile.get('email'),
            'company': profile.get('company'),
            'linkedin_url': profile.get('linkedin_url'),
            'auto_scraped': profile.get('auto_scraped', False),
            'last_updated': profile.get('last_updated'),
            'created_at': profile.get('created_at'),
            'has_comprehensive_profile': bool(profile.get('comprehensive_profile'))
        }
    
    def export_profile_to_dict(self, user_profile) -> Dict:
        """
        Convert UserProfile object to dictionary for storage.
        
        Args:
            user_profile: UserProfile object
            
        Returns:
            Dictionary representation
        """
        return {
            'name': user_profile.name,
            'email': user_profile.email,
            'company': user_profile.company,
            'linkedin_url': user_profile.linkedin_url,
            'notes': user_profile.notes,
            'interests': user_profile.interests,
            'communication_style': user_profile.communication_style,
            'previous_topics': user_profile.previous_topics,
            'meeting_history': [
                {
                    'date': h.date.isoformat(),
                    'duration': h.duration,
                    'topics': h.topics,
                    'sentiment': h.sentiment
                } for h in user_profile.meeting_history
            ],
            'web_urls': user_profile.web_urls,
            'auto_scraped': user_profile.auto_scraped,
            'comprehensive_profile': user_profile.comprehensive_profile,
            'personality_insights': user_profile.personality_insights,
            'social_presence': user_profile.social_presence,
            'conversation_topics': user_profile.conversation_topics,
            'rapport_tips': user_profile.rapport_tips
        }
    
    def import_profile_from_dict(self, data: Dict):
        """
        Convert dictionary to UserProfile object.
        
        Args:
            data: Dictionary with profile data
            
        Returns:
            UserProfile object
        """
        from src.core.knowledge_base import UserProfile, MeetingHistory
        from datetime import datetime
        
        profile = UserProfile(
            name=data.get('name', ''),
            email=data.get('email'),
            company=data.get('company'),
            linkedin_url=data.get('linkedin_url'),
            notes=data.get('notes'),
            interests=data.get('interests', []),
            communication_style=data.get('communication_style'),
            previous_topics=data.get('previous_topics', []),
            web_urls=data.get('web_urls', []),
            auto_scraped=data.get('auto_scraped', False),
            comprehensive_profile=data.get('comprehensive_profile'),
            personality_insights=data.get('personality_insights'),
            social_presence=data.get('social_presence'),
            conversation_topics=data.get('conversation_topics', []),
            rapport_tips=data.get('rapport_tips', [])
        )
        
        # Restore meeting history
        for h in data.get('meeting_history', []):
            history = MeetingHistory(
                date=datetime.fromisoformat(h['date']),
                duration=h.get('duration', 0),
                topics=h.get('topics', []),
                sentiment=h.get('sentiment', 'neutral')
            )
            profile.meeting_history.append(history)
        
        return profile
