"""Browser-based LinkedIn scraper with visible browser window for manual control."""
import time
from typing import Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import webbrowser


class BrowserLinkedInScraper:
    """
    LinkedIn scraper with VISIBLE browser window.
    User can manually log in and navigate while scraper extracts data.
    """
    
    def __init__(self, headless: bool = False):
        """
        Initialize scraper.
        
        Args:
            headless: If True, run without visible browser (not recommended for LinkedIn)
        """
        self.driver = None
        self.headless = headless
        self.wait_timeout = 30
    
    def _setup_driver(self):
        """Setup Edge browser with visible window."""
        try:
            options = EdgeOptions()
            
            if self.headless:
                options.add_argument('--headless')
            
            # Keep browser open and visible
            options.add_experimental_option("detach", True)
            
            # Anti-detection measures
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # User agent
            options.add_argument(
                'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0'
            )
            
            # Create driver
            self.driver = webdriver.Edge(options=options)
            self.driver.maximize_window()
            
            # Remove webdriver property
            self.driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )
            
            print("✓ Browser window opened (you can see it)")
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Edge browser: {e}")
    
    def scrape_profile_with_browser(self, linkedin_url: str, wait_for_manual_login: bool = True) -> Dict[str, Any]:
        """
        Scrape LinkedIn profile with VISIBLE browser.
        User can manually log in if needed.
        
        Args:
            linkedin_url: LinkedIn profile URL
            wait_for_manual_login: If True, wait for user to log in manually
            
        Returns:
            Dictionary with profile data
        """
        if not self.driver:
            self._setup_driver()
        
        profile_data = {
            "name": None,
            "headline": None,
            "location": None,
            "about": None,
            "experience": [],
            "education": [],
            "skills": [],
            "languages": [],
            "url": linkedin_url
        }
        
        try:
            print(f"\n{'='*60}")
            print(f"Opening LinkedIn profile in browser...")
            print(f"URL: {linkedin_url}")
            print(f"{'='*60}\n")
            
            # Navigate to profile
            self.driver.get(linkedin_url)
            time.sleep(3)
            
            # Check if login is required
            if "authwall" in self.driver.current_url or "login" in self.driver.current_url:
                print("\n" + "!"*60)
                print("⚠️  LINKEDIN LOGIN REQUIRED")
                print("!"*60)
                print("\nPlease log in to LinkedIn in the browser window.")
                print("The browser will stay open while you log in.")
                print("\nAfter logging in, the profile will be scraped automatically.")
                print("\nPress Enter in this console when you've logged in...")
                print("!"*60 + "\n")
                
                if wait_for_manual_login:
                    input()  # Wait for user to press Enter
                    
                    # Navigate to profile again after login
                    self.driver.get(linkedin_url)
                    time.sleep(3)
            
            # Wait for profile to load
            wait = WebDriverWait(self.driver, self.wait_timeout)
            
            # Extract name
            try:
                name_element = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h1.text-heading-xlarge"))
                )
                profile_data["name"] = name_element.text.strip()
                print(f"✓ Found name: {profile_data['name']}")
            except TimeoutException:
                print("✗ Could not find name")
            
            # Extract headline
            try:
                headline = self.driver.find_element(By.CSS_SELECTOR, "div.text-body-medium").text.strip()
                profile_data["headline"] = headline
                print(f"✓ Found headline: {headline[:60]}...")
            except NoSuchElementException:
                print("✗ Could not find headline")
            
            # Extract location
            try:
                location = self.driver.find_element(
                    By.CSS_SELECTOR, 
                    "span.text-body-small.inline.t-black--light.break-words"
                ).text.strip()
                profile_data["location"] = location
                print(f"✓ Found location: {location}")
            except NoSuchElementException:
                print("✗ Could not find location")
            
            # Scroll to load more content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            # Extract About section
            try:
                about_section = self.driver.find_element(By.ID, "about")
                about_text = about_section.find_element(
                    By.CSS_SELECTOR, 
                    "div.display-flex.ph5.pv3"
                ).text.strip()
                profile_data["about"] = about_text
                print(f"✓ Found about section ({len(about_text)} chars)")
            except (NoSuchElementException, Exception):
                print("✗ Could not find about section")
            
            # Extract Experience
            try:
                exp_section = self.driver.find_element(By.ID, "experience")
                exp_items = exp_section.find_elements(
                    By.CSS_SELECTOR, 
                    "li.artdeco-list__item"
                )
                
                for item in exp_items[:5]:  # Limit to 5 most recent
                    try:
                        title = item.find_element(By.CSS_SELECTOR, "span[aria-hidden='true']").text.strip()
                        company = item.find_elements(By.CSS_SELECTOR, "span.t-14.t-normal")[0].text.strip()
                        
                        profile_data["experience"].append({
                            "title": title,
                            "company": company
                        })
                    except:
                        pass
                
                print(f"✓ Found {len(profile_data['experience'])} experience entries")
            except (NoSuchElementException, Exception):
                print("✗ Could not find experience section")
            
            # Extract Education
            try:
                edu_section = self.driver.find_element(By.ID, "education")
                edu_items = edu_section.find_elements(
                    By.CSS_SELECTOR, 
                    "li.artdeco-list__item"
                )
                
                for item in edu_items[:3]:  # Limit to 3
                    try:
                        school = item.find_element(By.CSS_SELECTOR, "span[aria-hidden='true']").text.strip()
                        profile_data["education"].append(school)
                    except:
                        pass
                
                print(f"✓ Found {len(profile_data['education'])} education entries")
            except (NoSuchElementException, Exception):
                print("✗ Could not find education section")
            
            # Extract Skills
            try:
                skills_section = self.driver.find_element(By.ID, "skills")
                skill_items = skills_section.find_elements(
                    By.CSS_SELECTOR, 
                    "div.display-flex.align-items-center"
                )
                
                for item in skill_items[:10]:  # Limit to 10
                    try:
                        skill = item.find_element(By.CSS_SELECTOR, "span[aria-hidden='true']").text.strip()
                        if skill and skill not in profile_data["skills"]:
                            profile_data["skills"].append(skill)
                    except:
                        pass
                
                print(f"✓ Found {len(profile_data['skills'])} skills")
            except (NoSuchElementException, Exception):
                print("✗ Could not find skills section")
            
            print(f"\n{'='*60}")
            print("✓ Profile scraping completed!")
            print(f"{'='*60}\n")
            
            print("NOTE: Browser window will stay open for you to review.")
            print("You can close it manually when done.\n")
            
        except Exception as e:
            print(f"\n✗ Error scraping profile: {e}")
        
        return profile_data
    
    def quick_open_profile(self, linkedin_url: str):
        """
        Just open the LinkedIn profile in browser without scraping.
        User can manually review and copy information.
        
        Args:
            linkedin_url: LinkedIn profile URL
        """
        print(f"\nOpening LinkedIn profile in browser...")
        print(f"URL: {linkedin_url}\n")
        
        # Open in default browser
        webbrowser.open(linkedin_url)
        
        print("✓ Profile opened in your default browser.")
        print("You can manually review and copy information.\n")
    
    def close(self):
        """Close the browser."""
        if self.driver:
            try:
                self.driver.quit()
                print("Browser closed.")
            except:
                pass
    
    def __del__(self):
        """Cleanup."""
        # Don't auto-close browser (user may want to keep it open)
        pass


def scrape_with_visible_browser(linkedin_url: str) -> Dict[str, Any]:
    """
    Convenience function to scrape LinkedIn with visible browser.
    
    Args:
        linkedin_url: LinkedIn profile URL
        
    Returns:
        Profile data dictionary
    """
    scraper = BrowserLinkedInScraper(headless=False)
    data = scraper.scrape_profile_with_browser(linkedin_url, wait_for_manual_login=True)
    # Don't close browser - let user keep it open
    return data
