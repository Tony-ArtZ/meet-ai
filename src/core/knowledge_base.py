"""Knowledge base manager for storing and retrieving user information."""
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from src.config import Config


class UserProfile(BaseModel):
    """User profile information with comprehensive profiling fields."""
    name: str
    role: Optional[str] = None
    company: Optional[str] = None
    interests: List[str] = Field(default_factory=list)
    communication_style: Optional[str] = None
    previous_topics: List[str] = Field(default_factory=list)
    notes: str = ""
    linkedin_url: Optional[str] = None
    web_urls: List[str] = Field(default_factory=list)
    auto_scraped: bool = False
    
    # Enhanced comprehensive profile fields
    comprehensive_profile: Optional[Dict] = None  # Stores full analyzed profile
    personality_insights: Optional[Dict] = None
    social_presence: Optional[Dict] = None
    conversation_topics: List[Dict] = Field(default_factory=list)
    rapport_tips: List[str] = Field(default_factory=list)
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class MeetingContext(BaseModel):
    """Meeting context information."""
    meeting_id: str
    participant_name: str
    purpose: Optional[str] = None
    topics: List[str] = Field(default_factory=list)
    key_points: List[str] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=datetime.now)


class KnowledgeBase:
    """Manages user profiles and meeting context with RAG integration."""
    
    def __init__(self, data_dir: Path = Config.DATA_DIR, use_rag: bool = True):
        self.data_dir = data_dir
        self.profiles_file = data_dir / "profiles.json"
        self.meetings_file = data_dir / "meetings.json"
        self.use_rag = use_rag
        
        # Initialize RAG engine if enabled
        self.rag_engine = None
        if use_rag:
            try:
                from src.core.rag_engine import RAGEngine
                self.rag_engine = RAGEngine()
            except Exception as e:
                print(f"RAG engine not available: {e}")
                self.use_rag = False
        
        self._load_data()
    
    def _load_data(self):
        """Load existing data from files."""
        # Load profiles
        if self.profiles_file.exists():
            with open(self.profiles_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.profiles = {
                    name: UserProfile(**profile) 
                    for name, profile in data.items()
                }
        else:
            self.profiles = {}
        
        # Load meetings
        if self.meetings_file.exists():
            with open(self.meetings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.meetings = {
                    mid: MeetingContext(**meeting) 
                    for mid, meeting in data.items()
                }
        else:
            self.meetings = {}
    
    def _save_profiles(self):
        """Save profiles to file."""
        data = {
            name: profile.model_dump(mode='json') 
            for name, profile in self.profiles.items()
        }
        with open(self.profiles_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
    
    def _save_meetings(self):
        """Save meetings to file."""
        data = {
            mid: meeting.model_dump(mode='json') 
            for mid, meeting in self.meetings.items()
        }
        with open(self.meetings_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
    
    def add_profile(self, profile: UserProfile) -> None:
        """Add or update a user profile."""
        profile.updated_at = datetime.now()
        self.profiles[profile.name] = profile
        self._save_profiles()
    
    def get_profile(self, name: str) -> Optional[UserProfile]:
        """Get a user profile by name."""
        return self.profiles.get(name)
    
    def update_profile_notes(self, name: str, notes: str) -> None:
        """Update notes for a user profile."""
        if name in self.profiles:
            self.profiles[name].notes = notes
            self.profiles[name].updated_at = datetime.now()
            self._save_profiles()
    
    def add_previous_topic(self, name: str, topic: str) -> None:
        """Add a previous topic to a user profile."""
        if name in self.profiles:
            if topic not in self.profiles[name].previous_topics:
                self.profiles[name].previous_topics.append(topic)
                self.profiles[name].updated_at = datetime.now()
                self._save_profiles()
    
    def create_meeting_context(self, meeting_context: MeetingContext) -> None:
        """Create a new meeting context."""
        self.meetings[meeting_context.meeting_id] = meeting_context
        self._save_meetings()
    
    def update_meeting_context(self, meeting_id: str, **kwargs) -> None:
        """Update meeting context."""
        if meeting_id in self.meetings:
            meeting = self.meetings[meeting_id]
            for key, value in kwargs.items():
                if hasattr(meeting, key):
                    setattr(meeting, key, value)
            self._save_meetings()
    
    def get_meeting_context(self, meeting_id: str) -> Optional[MeetingContext]:
        """Get meeting context by ID."""
        return self.meetings.get(meeting_id)
    
    def get_context_summary(self, participant_name: str, use_rag: bool = True) -> str:
        """
        Get a summary of context for suggestions.
        
        Args:
            participant_name: Name of participant
            use_rag: Whether to use RAG for enhanced context
            
        Returns:
            Context summary string
        """
        profile = self.get_profile(participant_name)
        
        # If RAG is available and enabled, use it for rich context
        if use_rag and self.rag_engine:
            try:
                # Get RAG-based summary
                rag_summary = self.rag_engine.generate_profile_summary(participant_name)
                
                # Combine with profile data
                summary_parts = [f"Person: {participant_name}"]
                
                if profile:
                    if profile.role:
                        summary_parts.append(f"Role: {profile.role}")
                    if profile.company:
                        summary_parts.append(f"Company: {profile.company}")
                
                summary_parts.append(f"\nDetailed Information:\n{rag_summary}")
                
                if profile and profile.previous_topics:
                    summary_parts.append(f"\nPrevious topics: {', '.join(profile.previous_topics[-5:])}")
                
                return "\n".join(summary_parts)
            except Exception as e:
                print(f"Error getting RAG context: {e}")
        
        # Fallback to traditional profile-based summary
        if not profile:
            return f"No previous information about {participant_name}."
        
        summary_parts = [f"Person: {profile.name}"]
        
        if profile.role:
            summary_parts.append(f"Role: {profile.role}")
        if profile.company:
            summary_parts.append(f"Company: {profile.company}")
        if profile.interests:
            summary_parts.append(f"Interests: {', '.join(profile.interests)}")
        if profile.communication_style:
            summary_parts.append(f"Communication style: {profile.communication_style}")
        if profile.previous_topics:
            summary_parts.append(f"Previous topics: {', '.join(profile.previous_topics[-5:])}")
        if profile.notes:
            summary_parts.append(f"Notes: {profile.notes}")
        
        return "\n".join(summary_parts)
    
    def auto_populate_from_web(self, name: str, linkedin_url: Optional[str] = None, 
                                company: Optional[str] = None) -> UserProfile:
        """
        Automatically populate comprehensive profile from web sources.
        Uses smart scraping techniques to avoid detection.
        
        Args:
            name: Person's name
            linkedin_url: LinkedIn profile URL (optional)
            company: Company name for better search (optional)
            
        Returns:
            Populated user profile with comprehensive analysis
        """
        from src.core.smart_scraper import SmartScraper
        from src.core.profile_analyzer import ProfileAnalyzer
        
        print(f"\n{'='*60}")
        print(f"🔍 AUTO-POPULATING COMPREHENSIVE PROFILE: {name}")
        print(f"{'='*60}\n")
        
        # Create or get existing profile
        profile = self.get_profile(name)
        if not profile:
            profile = UserProfile(name=name)
        
        # Collect all raw data
        raw_data = {
            'name': name,
            'linkedin_data': {},
            'web_data': [],
            'social_media': {}
        }
        
        # Initialize smart scraper
        scraper = SmartScraper(timeout=10)
        
        # Try LinkedIn with basic scraping
        linkedin_data = {}
        if linkedin_url:
            try:
                print(f"📱 SCRAPING LINKEDIN (PUBLIC ACCESS)")
                print(f"URL: {linkedin_url}")
                print("-" * 60)
                
                linkedin_data = scraper.scrape_linkedin_basic(linkedin_url)
                
                if linkedin_data.get('success'):
                    raw_data['linkedin_data'] = linkedin_data
                    
                    # Update basic profile fields
                    if linkedin_data.get('name'):
                        profile.name = linkedin_data['name']
                    
                    profile.linkedin_url = linkedin_url
                    profile.auto_scraped = True
                    
                    # Add to RAG
                    if self.rag_engine:
                        self.rag_engine.add_documents(
                            name,
                            [{
                                'text': linkedin_data.get('text_content', ''),
                                'source': 'linkedin',
                                'type': 'profile'
                            }]
                        )
                    
                    print("\n✅ LinkedIn data extracted!")
                else:
                    print(f"\n⚠️ LinkedIn access limited: {linkedin_data.get('error', 'Unknown error')}")
                    print("Note: LinkedIn heavily restricts automated access")
                    print("Continuing with alternative sources...")
                    
            except Exception as e:
                print(f"\n❌ LinkedIn error: {e}")
                print("Continuing with alternative sources...")
        
        # Search web using alternative methods
        try:
            print(f"\n🌐 SEARCHING WEB (ALTERNATIVE SOURCES)")
            print("-" * 60)
            
            # Build search query
            search_query = name
            if company:
                search_query += f" {company}"
                profile.company = company
            
            print(f"Query: {search_query}")
            
            # Use DuckDuckGo + specific platform searches
            search_results = scraper.search_person_alternative(name, company)
            print(f"Found {len(search_results)} results from multiple sources")
            
            # Scrape results
            for i, result in enumerate(search_results[:5], 1):
                try:
                    source = result.get('source', 'web')
                    url_display = result['url'][:60] + '...' if len(result['url']) > 60 else result['url']
                    print(f"\n[{i}/{min(5, len(search_results))}] {source.upper()}: {url_display}")
                    
                    web_data = scraper.scrape_url_smart(result['url'])
                    
                    if web_data.get('success'):
                        profile.web_urls.append(result['url'])
                        raw_data['web_data'].append(web_data)
                        
                        # Detect social media
                        if 'github.com' in result['url']:
                            raw_data['social_media']['github'] = result['url']
                        elif 'medium.com' in result['url']:
                            raw_data['social_media']['medium'] = result['url']
                        elif 'twitter.com' in result['url'] or 'x.com' in result['url']:
                            raw_data['social_media']['twitter'] = result['url']
                        
                        # Add to RAG
                        if self.rag_engine and web_data.get('text_content'):
                            self.rag_engine.add_documents(
                                name,
                                [{
                                    'text': web_data['text_content'],
                                    'source': source,
                                    'type': 'web_content'
                                }]
                            )
                    else:
                        print(f"✗ Failed: {web_data.get('error', 'Unknown')}")
                        
                except Exception as e:
                    print(f"✗ Error: {str(e)[:50]}")
            
            print(f"\n✅ Web scraping complete! Processed {len(raw_data['web_data'])} pages")
            
        except Exception as e:
            print(f"\n❌ Web search error: {e}")
        
        # Close scraper
        scraper.close()
        
        # Comprehensive Profile Analysis
        try:
            print(f"\n🧠 ANALYZING COMPREHENSIVE PROFILE")
            print("-" * 60)
            
            analyzer = ProfileAnalyzer()
            comprehensive_profile = analyzer.analyze_comprehensive_profile(raw_data)
            
            # Store comprehensive profile
            profile.comprehensive_profile = comprehensive_profile
            profile.personality_insights = comprehensive_profile.get('personality_traits')
            profile.social_presence = comprehensive_profile.get('social_presence')
            profile.conversation_topics = comprehensive_profile.get('conversation_topics', [])
            profile.rapport_tips = comprehensive_profile.get('rapport_building_tips', [])
            
            # Update communication style from analysis
            comm_style = comprehensive_profile.get('communication_style', {})
            if comm_style:
                profile.communication_style = f"{comm_style.get('tone', 'professional')} - {comm_style.get('self_presentation', 'balanced')}"
            
            # Update interests from analysis
            interests = comprehensive_profile.get('interests', {})
            if interests and interests.get('professional'):
                profile.interests = interests['professional'][:5]
            
            print("✅ Profile analysis complete!")
            
            # Generate and display briefing
            briefing = analyzer.generate_meeting_briefing(comprehensive_profile)
            print(f"\n{briefing}")
            
        except Exception as e:
            print(f"\n⚠️ Profile analysis error: {e}")
            print("Basic profile created without comprehensive analysis")
        
        # Mark as auto-scraped
        profile.auto_scraped = True
        
        # Save profile
        self.add_profile(profile)
        
        print(f"\n{'='*60}")
        print(f"✅ PROFILE COMPLETED FOR: {name}")
        print(f"{'='*60}\n")
        
        return profile
    
    def list_profiles(self) -> List[str]:
        """List all profile names."""
        return list(self.profiles.keys())
