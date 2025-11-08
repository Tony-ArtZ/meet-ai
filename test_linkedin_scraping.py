"""
Test script for debugging LinkedIn scraping issues.
"""

import sys
import traceback
from src.core.linkedin_auth_scraper import LinkedInAuthScraper


def test_linkedin_scraping():
    """Test LinkedIn scraping with detailed error reporting."""
    
    scraper = LinkedInAuthScraper()
    
    try:
        # Test manual login
        print("=" * 60)
        print("LINKEDIN SCRAPING DEBUG TEST")
        print("=" * 60)
        
        # Manual login
        success = scraper.login_manual()
        
        if not success:
            print("❌ Login failed!")
            return
        
        # Test profile URL
        test_url = "https://www.linkedin.com/in/adarsh-upadhyay-8b8a55232/"
        
        print(f"\n{'=' * 60}")
        print(f"Testing profile: {test_url}")
        print(f"{'=' * 60}\n")
        
        # Attempt to scrape
        profile = scraper.scrape_profile(test_url)
        
        if profile and profile.get('success'):
            print("\n" + "=" * 60)
            print("✅ SCRAPING SUCCESSFUL!")
            print("=" * 60)
            print(f"Name: {profile.get('name', 'N/A')}")
            print(f"Headline: {profile.get('headline', 'N/A')}")
            print(f"Location: {profile.get('location', 'N/A')}")
            print(f"About: {profile.get('about', 'N/A')[:100]}...")
            print(f"Experiences: {len(profile.get('experiences', []))}")
            print(f"Education: {len(profile.get('education', []))}")
            print("=" * 60)
        else:
            print("\n❌ Scraping failed!")
            print(f"Error: {profile.get('error', 'Unknown error')}")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ EXCEPTION OCCURRED")
        print("=" * 60)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("\nFull traceback:")
        print("-" * 60)
        traceback.print_exc()
        print("-" * 60)
    
    finally:
        print("\n🔒 Closing browser...")
        scraper.close()


if __name__ == "__main__":
    test_linkedin_scraping()
