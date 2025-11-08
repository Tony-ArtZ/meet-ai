"""LinkedIn profile scraper using Selenium for dynamic content."""
import time
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import re


class LinkedInScraper:
    """LinkedIn profile scraper using Selenium with Edge browser."""
    
    def __init__(self, headless: bool = True):
        """
        Initialize LinkedIn scraper.
        
        Args:
            headless: Run browser in headless mode
        """
        self.headless = headless
        self.driver = None
    
    def _init_driver(self):
        """Initialize Edge WebDriver."""
        if self.driver:
            return
        
        from pathlib import Path
        
        options = Options()
        if self.headless:
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Add user agent
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0')
        
        try:
            print("Using Microsoft Edge browser...")
            self.driver = webdriver.Edge(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            print(f"Error initializing Edge driver: {e}")
            print("\nTroubleshooting:")
            print("1. Edge browser should be pre-installed on Windows")
            print("2. EdgeDriver is usually auto-installed with Edge")
            print("3. If this fails, try: pip install msedge-selenium-tools")
            raise
    
    def scrape_profile_url(self, profile_url: str, timeout: int = 15) -> Dict[str, any]:
        """
        Scrape LinkedIn profile from URL.
        
        Note: LinkedIn heavily restricts scraping. This works for public profiles
        without login, but has limitations. For production, use LinkedIn API.
        
        Args:
            profile_url: LinkedIn profile URL
            timeout: Maximum time to wait for page load (seconds)
            
        Returns:
            Dictionary with profile information
        """
        try:
            self._init_driver()
            
            print(f"Scraping LinkedIn profile: {profile_url}")
            print(f"⏱️ Timeout set to {timeout} seconds...")
            
            # Set page load timeout
            self.driver.set_page_load_timeout(timeout)
            
            try:
                self.driver.get(profile_url)
            except Exception as e:
                print(f"⚠️ Page load timeout or error: {e}")
                print("Proceeding with partial data...")
            
            # Wait for page load
            time.sleep(3)
            
            profile_data = {
                'url': profile_url,
                'name': '',
                'headline': '',
                'location': '',
                'about': '',
                'experience': [],
                'education': [],
                'skills': [],
                'success': False
            }
            
            # Try to extract data with individual timeouts
            try:
                profile_data['name'] = self._extract_name()
                print(f"✓ Extracted name: {profile_data['name'][:30]}")
            except Exception as e:
                print(f"✗ Could not extract name: {e}")
            
            try:
                profile_data['headline'] = self._extract_headline()
                print(f"✓ Extracted headline: {profile_data['headline'][:50]}")
            except Exception as e:
                print(f"✗ Could not extract headline: {e}")
            
            try:
                profile_data['location'] = self._extract_location()
                print(f"✓ Extracted location: {profile_data['location']}")
            except Exception as e:
                print(f"✗ Could not extract location: {e}")
            
            try:
                profile_data['about'] = self._extract_about()
                print(f"✓ Extracted about section ({len(profile_data['about'])} chars)")
            except Exception as e:
                print(f"✗ Could not extract about: {e}")
            
            try:
                profile_data['experience'] = self._extract_experience()
                print(f"✓ Extracted {len(profile_data['experience'])} experience entries")
            except Exception as e:
                print(f"✗ Could not extract experience: {e}")
            
            try:
                profile_data['education'] = self._extract_education()
                print(f"✓ Extracted {len(profile_data['education'])} education entries")
            except Exception as e:
                print(f"✗ Could not extract education: {e}")
            
            try:
                profile_data['skills'] = self._extract_skills()
                print(f"✓ Extracted {len(profile_data['skills'])} skills")
            except Exception as e:
                print(f"✗ Could not extract skills: {e}")
            
            # Mark as successful if we got at least name or headline
            if profile_data['name'] or profile_data['headline']:
                profile_data['success'] = True
                print("✅ LinkedIn scraping completed successfully")
            else:
                print("⚠️ LinkedIn scraping completed with limited data")
            
            return profile_data
            
        except Exception as e:
            print(f"❌ Error scraping LinkedIn profile: {e}")
            return {
                'url': profile_url,
                'success': False,
                'error': str(e)
            }
    
    def search_person(self, name: str, company: Optional[str] = None) -> Dict[str, any]:
        """
        Search for a person on LinkedIn and scrape their profile.
        
        Args:
            name: Person's name
            company: Optional company name for better search
            
        Returns:
            Profile data dictionary
        """
        try:
            self._init_driver()
            
            # Build search query
            query = name
            if company:
                query += f" {company}"
            
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={query.replace(' ', '%20')}"
            
            print(f"Searching LinkedIn for: {query}")
            self.driver.get(search_url)
            time.sleep(3)
            
            # Try to find first profile link
            try:
                profile_links = self.driver.find_elements(By.CSS_SELECTOR, "a.app-aware-link[href*='/in/']")
                if profile_links:
                    profile_url = profile_links[0].get_attribute('href')
                    return self.scrape_profile_url(profile_url)
            except Exception as e:
                print(f"Error finding profile link: {e}")
            
            return {
                'name': name,
                'success': False,
                'error': 'Profile not found or inaccessible'
            }
            
        except Exception as e:
            print(f"Error searching LinkedIn: {e}")
            return {
                'name': name,
                'success': False,
                'error': str(e)
            }
    
    def _extract_name(self) -> str:
        """Extract person's name from profile."""
        try:
            selectors = [
                "h1.text-heading-xlarge",
                "h1.top-card-layout__title",
                "div.ph5 h1"
            ]
            
            for selector in selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    return element.text.strip()
                except NoSuchElementException:
                    continue
            
            return ""
        except Exception as e:
            print(f"Error extracting name: {e}")
            return ""
    
    def _extract_headline(self) -> str:
        """Extract headline/title."""
        try:
            selectors = [
                "div.text-body-medium",
                "h2.top-card-layout__headline",
                "div.ph5 h2"
            ]
            
            for selector in selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = element.text.strip()
                    if text and len(text) < 200:
                        return text
                except NoSuchElementException:
                    continue
            
            return ""
        except Exception as e:
            print(f"Error extracting headline: {e}")
            return ""
    
    def _extract_location(self) -> str:
        """Extract location."""
        try:
            selectors = [
                "span.text-body-small",
                "div.top-card__subline-item"
            ]
            
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        # Location usually contains country or city names
                        if text and any(keyword in text.lower() for keyword in ['area', ',', 'united', 'states']):
                            return text
                except NoSuchElementException:
                    continue
            
            return ""
        except Exception as e:
            print(f"Error extracting location: {e}")
            return ""
    
    def _extract_about(self) -> str:
        """Extract about/summary section."""
        try:
            # Click "see more" if present
            try:
                see_more = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='more']")
                see_more.click()
                time.sleep(1)
            except:
                pass
            
            selectors = [
                "div.display-flex.ph5 div.full-width",
                "section.artdeco-card div.display-flex.full-width",
                "div.pv-about-section"
            ]
            
            for selector in selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = element.text.strip()
                    if text and len(text) > 50:
                        return text[:1000]
                except NoSuchElementException:
                    continue
            
            return ""
        except Exception as e:
            print(f"Error extracting about: {e}")
            return ""
    
    def _extract_experience(self) -> list:
        """Extract work experience."""
        try:
            experiences = []
            
            # Try to find experience section
            exp_selectors = [
                "section#experience",
                "div[id*='experience']",
                "section.artdeco-card.pv-profile-card"
            ]
            
            for selector in exp_selectors:
                try:
                    section = self.driver.find_element(By.CSS_SELECTOR, selector)
                    # Extract job titles and companies
                    jobs = section.find_elements(By.CSS_SELECTOR, "li")
                    
                    for job in jobs[:5]:  # Limit to 5 most recent
                        text = job.text.strip()
                        if text and len(text) > 10:
                            experiences.append(text)
                    
                    if experiences:
                        break
                except NoSuchElementException:
                    continue
            
            return experiences
        except Exception as e:
            print(f"Error extracting experience: {e}")
            return []
    
    def _extract_education(self) -> list:
        """Extract education."""
        try:
            education = []
            
            edu_selectors = [
                "section#education",
                "div[id*='education']"
            ]
            
            for selector in edu_selectors:
                try:
                    section = self.driver.find_element(By.CSS_SELECTOR, selector)
                    schools = section.find_elements(By.CSS_SELECTOR, "li")
                    
                    for school in schools[:3]:  # Limit to 3
                        text = school.text.strip()
                        if text:
                            education.append(text)
                    
                    if education:
                        break
                except NoSuchElementException:
                    continue
            
            return education
        except Exception as e:
            print(f"Error extracting education: {e}")
            return []
    
    def _extract_skills(self) -> list:
        """Extract skills."""
        try:
            skills = []
            
            skill_selectors = [
                "section#skills",
                "div[id*='skills']"
            ]
            
            for selector in skill_selectors:
                try:
                    section = self.driver.find_element(By.CSS_SELECTOR, selector)
                    skill_elements = section.find_elements(By.CSS_SELECTOR, "span")
                    
                    for skill in skill_elements[:10]:  # Limit to 10
                        text = skill.text.strip()
                        if text and len(text) < 50:
                            skills.append(text)
                    
                    if skills:
                        break
                except NoSuchElementException:
                    continue
            
            return skills
        except Exception as e:
            print(f"Error extracting skills: {e}")
            return []
    
    def close(self):
        """Close the browser."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Cleanup on deletion."""
        self.close()
