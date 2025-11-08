"""
Refactored Profile Manager - Coordinates all profile operations.
Handles storage, scraping, LinkedIn auth, and prevents duplicates.
"""

from typing import Optional, Dict, Tuple
from src.core.profile_storage import ProfileStorage
from src.core.linkedin_auth_scraper import LinkedInAuthScraper
from src.core.multi_search_engine import MultiSearchEngine
from src.core.profile_analyzer import ProfileAnalyzer
from src.core.smart_scraper import SmartScraper
import tkinter.messagebox as messagebox


class ProfileManager:
    """Manages complete profile lifecycle."""
    
    def __init__(self, data_dir: str = "data/profiles"):
        """
        Initialize profile manager.
        
        Args:
            data_dir: Directory for profile storage
        """
        self.storage = ProfileStorage(data_dir)
        self.linkedin_scraper = None
        self.linkedin_logged_in = False
        
        print("✅ Profile Manager initialized")
    
    def profile_exists(self, name: str) -> bool:
        """Check if profile already exists."""
        return self.storage.profile_exists(name)
    
    def get_profile(self, name: str) -> Optional[Dict]:
        """Load existing profile."""
        return self.storage.load_profile(name)
    
    def delete_profile(self, name: str) -> bool:
        """Delete a profile."""
        return self.storage.delete_profile(name)
    
    def list_all_profiles(self) -> list:
        """List all saved profiles."""
        return self.storage.list_all_profiles()
    
    def linkedin_login(self, email: str = None, password: str = None, manual: bool = True) -> bool:
        """
        Login to LinkedIn.
        
        Args:
            email: LinkedIn email (optional if manual=True)
            password: LinkedIn password (optional if manual=True)
            manual: If True, opens browser for manual login
            
        Returns:
            True if logged in successfully
        """
        if self.linkedin_logged_in and self.linkedin_scraper:
            print("✅ Already logged into LinkedIn")
            return True
        
        try:
            self.linkedin_scraper = LinkedInAuthScraper()
            
            if manual:
                success = self.linkedin_scraper.login_manual()
            elif email and password:
                success = self.linkedin_scraper.login_with_credentials(email, password)
            else:
                print("❌ Need either manual=True or email+password")
                return False
            
            self.linkedin_logged_in = success
            return success
            
        except Exception as e:
            print(f"❌ LinkedIn login error: {e}")
            return False
    
    def create_comprehensive_profile(
        self,
        name: str,
        email: Optional[str] = None,
        company: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        force_rescrape: bool = False,
        use_linkedin_auth: bool = True
    ) -> Tuple[Dict, str]:
        """
        Create or load a comprehensive profile.
        
        Args:
            name: Person's name
            email: Email address (optional)
            company: Company name (optional)
            linkedin_url: LinkedIn profile URL (optional)
            force_rescrape: If True, rescrape even if profile exists
            use_linkedin_auth: If True, use authenticated LinkedIn scraping
            
        Returns:
            Tuple of (profile_dict, status_message)
        """
        print(f"\n{'='*70}")
        print(f"📋 PROFILE MANAGER: {name}")
        print(f"{'='*70}\n")
        
        # Check if profile exists
        if not force_rescrape and self.profile_exists(name):
            print(f"📂 Profile already exists for {name}")
            profile = self.storage.load_profile(name)
            
            if profile:
                print(f"✅ Loaded existing profile")
                print(f"   Created: {profile.get('created_at', 'Unknown')[:10]}")
                print(f"   Last updated: {profile.get('last_updated', 'Unknown')[:10]}")
                print(f"   Auto-scraped: {profile.get('auto_scraped', False)}")
                
                return profile, "profile_loaded"
        
        # Create new profile
        print(f"🆕 Creating new profile for {name}...")
        
        profile_data = {
            'name': name,
            'email': email,
            'company': company,
            'linkedin_url': linkedin_url,
            'auto_scraped': False,
            'web_urls': [],
            'interests': [],
            'previous_topics': [],
            'meeting_history': []
        }
        
        # Collect data from various sources
        raw_data = {
            'name': name,
            'linkedin_data': {},
            'web_data': [],
            'social_media': {}
        }
        
        # 1. Try LinkedIn with authentication if available
        if linkedin_url and use_linkedin_auth:
            linkedin_data = self._scrape_linkedin_authenticated(linkedin_url)
            if linkedin_data and linkedin_data.get('success'):
                raw_data['linkedin_data'] = linkedin_data
                profile_data['linkedin_url'] = linkedin_url
                
                # Update basic fields
                if linkedin_data.get('name'):
                    profile_data['name'] = linkedin_data['name']
                if linkedin_data.get('company'):
                    profile_data['company'] = linkedin_data['company']
        
        # 2. Search web using multi-engine system
        web_results = self._search_web_multi(name, company)
        
        # 3. Scrape web results
        web_data = self._scrape_web_results(web_results, raw_data)
        profile_data['web_urls'] = [r['url'] for r in web_results[:5]]
        
        # 4. Comprehensive AI Analysis
        comprehensive_profile = self._analyze_profile(raw_data)
        
        if comprehensive_profile:
            profile_data['comprehensive_profile'] = comprehensive_profile
            profile_data['personality_insights'] = comprehensive_profile.get('personality_traits')
            profile_data['social_presence'] = comprehensive_profile.get('social_presence')
            profile_data['conversation_topics'] = comprehensive_profile.get('conversation_topics', [])
            profile_data['rapport_tips'] = comprehensive_profile.get('rapport_building_tips', [])
            
            # Extract interests
            interests = comprehensive_profile.get('interests', {})
            if interests and interests.get('professional'):
                profile_data['interests'] = interests['professional'][:5]
        
        # Mark as auto-scraped
        profile_data['auto_scraped'] = True
        
        # 5. Save profile
        if self.storage.save_profile(profile_data):
            print(f"\n{'='*70}")
            print(f"✅ PROFILE CREATED AND SAVED: {name}")
            print(f"{'='*70}\n")
            return profile_data, "profile_created"
        else:
            print(f"\n⚠️ Profile created but not saved")
            return profile_data, "profile_not_saved"
    
    def _scrape_linkedin_authenticated(self, linkedin_url: str) -> Optional[Dict]:
        """
        Scrape LinkedIn with authentication.
        
        Args:
            linkedin_url: LinkedIn profile URL
            
        Returns:
            Profile data dictionary or None
        """
        try:
            print(f"\n📱 SCRAPING LINKEDIN (AUTHENTICATED)")
            print(f"URL: {linkedin_url}")
            print("-" * 60)
            
            # Check if logged in
            if not self.linkedin_logged_in:
                print("⚠️ Not logged into LinkedIn")
                print("   Prompting for login...")
                
                # Ask user for login method
                if messagebox.askyesno(
                    "LinkedIn Login Required",
                    "Would you like to login to LinkedIn manually?\n\n"
                    "Click 'Yes' to open browser for manual login\n"
                    "Click 'No' to skip LinkedIn scraping"
                ):
                    if not self.linkedin_login(manual=True):
                        print("❌ LinkedIn login failed")
                        return None
                else:
                    print("⏭️ Skipping LinkedIn scraping")
                    return None
            
            # Scrape profile
            profile_data = self.linkedin_scraper.scrape_profile(linkedin_url)
            
            if profile_data and profile_data.get('success'):
                print("✅ LinkedIn data extracted!")
                return profile_data
            else:
                print(f"❌ LinkedIn scraping failed: {profile_data.get('error', 'Unknown error')}")
                return None
                
        except Exception as e:
            print(f"❌ LinkedIn error: {e}")
            return None
    
    def _search_web_multi(self, name: str, company: Optional[str] = None) -> list:
        """
        Search web using multiple search engines.
        
        Args:
            name: Person's name
            company: Company name (optional)
            
        Returns:
            List of search results
        """
        try:
            print(f"\n🌐 SEARCHING WEB (MULTI-ENGINE)")
            print("-" * 60)
            
            # Build query
            query = name
            if company:
                query += f" {company}"
            
            # Use multi-engine search
            search_engine = MultiSearchEngine(timeout=10)
            results = search_engine.search_multi(query, max_results_per_engine=3)
            search_engine.close()
            
            return results
            
        except Exception as e:
            print(f"❌ Web search error: {e}")
            return []
    
    def _scrape_web_results(self, results: list, raw_data: Dict) -> list:
        """
        Scrape content from web search results.
        
        Args:
            results: List of search results
            raw_data: Dictionary to store scraped data
            
        Returns:
            List of scraped data
        """
        try:
            print(f"\n📄 SCRAPING WEB CONTENT")
            print("-" * 60)
            
            scraper = SmartScraper(timeout=10)
            scraped_data = []
            
            for i, result in enumerate(results[:5], 1):
                try:
                    url_display = result['url'][:60] + '...' if len(result['url']) > 60 else result['url']
                    print(f"[{i}/5] {result['source'].upper()}: {url_display}")
                    
                    web_data = scraper.scrape_url_smart(result['url'])
                    
                    if web_data.get('success'):
                        scraped_data.append(web_data)
                        raw_data['web_data'].append(web_data)
                        
                        # Detect social media
                        url = result['url'].lower()
                        if 'github.com' in url:
                            raw_data['social_media']['github'] = result['url']
                        elif 'medium.com' in url:
                            raw_data['social_media']['medium'] = result['url']
                        elif 'twitter.com' in url or 'x.com' in url:
                            raw_data['social_media']['twitter'] = result['url']
                        
                        print(f"✓ Scraped successfully")
                    else:
                        print(f"✗ Failed: {web_data.get('error', 'Unknown')}")
                        
                except Exception as e:
                    print(f"✗ Error: {str(e)[:50]}")
            
            scraper.close()
            print(f"\n✅ Scraped {len(scraped_data)} pages")
            return scraped_data
            
        except Exception as e:
            print(f"❌ Scraping error: {e}")
            return []
    
    def _analyze_profile(self, raw_data: Dict) -> Optional[Dict]:
        """
        Analyze profile using AI.
        
        Args:
            raw_data: Dictionary with scraped data
            
        Returns:
            Comprehensive profile dictionary or None
        """
        try:
            print(f"\n🧠 AI PROFILE ANALYSIS")
            print("-" * 60)
            
            analyzer = ProfileAnalyzer()
            comprehensive_profile = analyzer.analyze_comprehensive_profile(raw_data)
            
            print("✅ Profile analysis complete!")
            
            # Generate briefing
            briefing = analyzer.generate_meeting_briefing(comprehensive_profile)
            print(f"\n{briefing}")
            
            return comprehensive_profile
            
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            return None
    
    def close(self):
        """Clean up resources."""
        if self.linkedin_scraper:
            self.linkedin_scraper.close()
