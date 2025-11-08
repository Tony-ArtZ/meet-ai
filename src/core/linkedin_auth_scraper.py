
from linkedin_scraper import Person, actions
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions
import os
from typing import Optional, Dict
import time


class LinkedInAuthScraper:
    
    def __init__(self):
        self.driver = None
        self.logged_in = False
    
    def _init_driver(self, headless: bool = False) -> webdriver.Edge:
        options = EdgeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--start-maximized')
        
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        driver = webdriver.Edge(options=options)
        return driver
    
    def login_with_credentials(self, email: str, password: str) -> bool:
        try:
            print("\n🔐 Logging into LinkedIn...")
            
            if not self.driver:
                self.driver = self._init_driver(headless=False)
            
            actions.login(self.driver, email, password)
            
            time.sleep(3)
            
            if "feed" in self.driver.current_url or "in/" in self.driver.current_url:
                self.logged_in = True
                print("✅ Successfully logged into LinkedIn!")
                return True
            else:
                print("❌ Login failed - please check credentials")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def login_manual(self) -> bool:
        try:
            print("\n🌐 Opening LinkedIn login page...")
            print("Please log in manually in the browser window.")
            
            if not self.driver:
                self.driver = self._init_driver(headless=False)
            
            self.driver.get("https://www.linkedin.com/login")
            
            print("\n⏳ Waiting for you to log in...")
            print("   1. Enter your email and password")
            print("   2. Complete any verification if needed")
            print("   3. Press Enter here when you're logged in\n")
            
            input("Press Enter after you've logged in...")
            
            current_url = self.driver.current_url
            if "feed" in current_url or "in/" in current_url:
                self.logged_in = True
                print("✅ Login confirmed!")
                return True
            else:
                print("⚠️ Login could not be verified, but continuing anyway...")
                self.logged_in = True  # Assume logged in
                return True
                
        except Exception as e:
            print(f"❌ Manual login error: {e}")
            return False
    
    def scrape_profile(self, linkedin_url: str) -> Optional[Dict]:
        if not self.logged_in:
            print("❌ Not logged in! Please login first.")
            return None
        
        try:
            print(f"\n📱 Scraping LinkedIn profile...")
            print(f"URL: {linkedin_url}")
            
            try:
                person = Person(linkedin_url, driver=self.driver, close_on_complete=False)
            except ValueError as ve:
                if "too many values to unpack" in str(ve):
                    print(f"⚠️  LinkedIn API structure changed. Error: {ve}")
                    print("   Attempting alternative scraping method...")
                    return self._scrape_profile_fallback(linkedin_url)
                else:
                    raise
            except Exception as init_error:
                print(f"⚠️  Error initializing Person object: {init_error}")
                print("   Attempting alternative scraping method...")
                return self._scrape_profile_fallback(linkedin_url)
            
            if hasattr(person, 'experiences') and person.experiences:
                try:
                    experiences_list = person.experiences
                    
                    if isinstance(experiences_list, dict):
                        experiences_list = list(experiences_list.values())
                    
                    if not isinstance(experiences_list, list):
                        experiences_list = list(experiences_list) if experiences_list else []
                    
                    for exp in experiences_list[:5]:  # Top 5
                        try:
                            if isinstance(exp, dict):
                                exp_dict = {
                                    'title': exp.get('position_title', exp.get('title', '')),
                                    'company': exp.get('institution_name', exp.get('company', '')),
                                    'duration': exp.get('duration', exp.get('dates', '')),
                                    'location': exp.get('location', ''),
                                    'description': exp.get('description', '')
                                }
                            else:
                                exp_dict = {
                                    'title': getattr(exp, 'position_title', getattr(exp, 'title', '')),
                                    'company': getattr(exp, 'institution_name', getattr(exp, 'company', '')),
                                    'duration': getattr(exp, 'duration', getattr(exp, 'dates', '')),
                                    'location': getattr(exp, 'location', ''),
                                    'description': getattr(exp, 'description', '')
                                }
                            profile_data['experiences'].append(exp_dict)
                        except Exception as exp_err:
                            print(f"⚠️  Error parsing individual experience: {exp_err}")
                            continue
                except Exception as e:
                    print(f"⚠️  Error parsing experiences: {e}")
            
            if hasattr(person, 'educations') and person.educations:
                try:
                    educations_list = person.educations
                    
                    if isinstance(educations_list, dict):
                        educations_list = list(educations_list.values())
                    
                    if not isinstance(educations_list, list):
                        educations_list = list(educations_list) if educations_list else []
                    
                    for edu in educations_list[:3]:  # Top 3
                        try:
                            if isinstance(edu, dict):
                                edu_dict = {
                                    'school': edu.get('institution_name', edu.get('school', '')),
                                    'degree': edu.get('degree', ''),
                                    'field': edu.get('field_of_study', edu.get('field', '')),
                                    'dates': edu.get('dates', '')
                                }
                            else:
                                edu_dict = {
                                    'school': getattr(edu, 'institution_name', getattr(edu, 'school', '')),
                                    'degree': getattr(edu, 'degree', ''),
                                    'field': getattr(edu, 'field_of_study', getattr(edu, 'field', '')),
                                    'dates': getattr(edu, 'dates', '')
                                }
                            profile_data['education'].append(edu_dict)
                        except Exception as edu_err:
                            print(f"⚠️  Error parsing individual education: {edu_err}")
                            continue
                except Exception as e:
                    print(f"⚠️  Error parsing education: {e}")
            
            text_parts = [
                f"Name: {profile_data['name']}",
                f"Headline: {profile_data['headline']}",
                f"Location: {profile_data['location']}",
                f"About: {profile_data['about']}"
            ]
            
            if profile_data['experiences']:
                text_parts.append("\nExperience:")
                for exp in profile_data['experiences']:
                    text_parts.append(f"- {exp['title']} at {exp['company']}")
                    if exp['description']:
                        text_parts.append(f"  {exp['description'][:200]}")
            
            if profile_data['education']:
                text_parts.append("\nEducation:")
                for edu in profile_data['education']:
                    text_parts.append(f"- {edu['degree']} from {edu['school']}")
            
            profile_data['text_content'] = "\n".join(text_parts)
            
            print("✅ Profile scraped successfully!")
            print(f"   Name: {profile_data['name']}")
            print(f"   Headline: {profile_data['headline']}")
            print(f"   Experiences: {len(profile_data['experiences'])}")
            print(f"   Education: {len(profile_data['education'])}")
            
            return profile_data
            
        except Exception as e:
            print(f"❌ Error scraping profile: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _scrape_profile_fallback(self, linkedin_url: str) -> Optional[Dict]:
        """Fallback method using direct Selenium with flexible selectors."""
        try:
            from selenium.webdriver.common.by import By
            
            print("🔄 Using fallback scraping method...")
            
            self.driver.get(linkedin_url)
            time.sleep(4)  # Give page time to load
            
            profile_data = {
                'success': True,
                'name': '',
                'headline': '',
                'location': '',
                'about': '',
                'company': '',
                'experiences': [],
                'education': [],
                'skills': [],
                'text_content': ''
            }
            
            # Try multiple selectors for name
            name_selectors = [
                "h1.text-heading-xlarge",
                "h1[class*='inline']",
                "h1",
                "div.ph5 h1"
            ]
            for selector in name_selectors:
                try:
                    name_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if name_elem.text.strip():
                        profile_data['name'] = name_elem.text.strip()
                        print(f"   ✓ Extracted name: {profile_data['name']}")
                        break
                except:
                    continue
            
            # Try multiple selectors for headline
            headline_selectors = [
                "div.text-body-medium",
                "div[class*='headline']",
                "h2.mt1",
                "div.ph5 h2",
                "div.pv-text-details__left-panel div"
            ]
            for selector in headline_selectors:
                try:
                    headline_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = headline_elem.text.strip()
                    if text and len(text) < 300 and text != profile_data['name']:
                        profile_data['headline'] = text
                        print(f"   ✓ Extracted headline: {profile_data['headline'][:50]}...")
                        break
                except:
                    continue
            
            # Try multiple selectors for location
            location_selectors = [
                "span.text-body-small",
                "div[class*='location']",
                "span.t-black--light",
                "div.pv-text-details__left-panel span"
            ]
            for selector in location_selectors:
                try:
                    location_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = location_elem.text.strip()
                    if text and text != profile_data['headline']:
                        profile_data['location'] = text
                        print(f"   ✓ Extracted location: {profile_data['location']}")
                        break
                except:
                    continue
            
            # Try multiple selectors for about section
            about_selectors = [
                "div[class*='about'] div.full-width",
                "section[id*='about'] div",
                "div.pv-shared-text-with-see-more",
                "#about ~ * div",
                "div.display-flex.ph5 div"
            ]
            for selector in about_selectors:
                try:
                    about_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    text = about_elem.text.strip()
                    if text and len(text) > 20:
                        profile_data['about'] = text[:500]
                        print(f"   ✓ Extracted about: {len(profile_data['about'])} characters")
                        break
                except:
                    continue
            
            # Try to extract experiences
            try:
                exp_elements = self.driver.find_elements(By.CSS_SELECTOR, "li.artdeco-list__item, section#experience li")
                for i, elem in enumerate(exp_elements[:5]):
                    text = elem.text.strip()
                    if text and len(text) > 10:
                        profile_data['experiences'].append({'text': text})
                        if i == 0:
                            print(f"   ✓ Extracted {len(exp_elements[:5])} experience entries")
            except Exception as e:
                print(f"   ⚠ Could not extract experiences: {type(e).__name__}")
            
            # If we got minimal data, try getting page source text
            if not profile_data['name'] and not profile_data['headline']:
                print("   ⚠ Trying to extract from page text...")
                try:
                    page_text = self.driver.find_element(By.TAG_NAME, "body").text
                    lines = [l.strip() for l in page_text.split('\n') if l.strip()]
                    if len(lines) > 0:
                        profile_data['name'] = lines[0][:100]
                    if len(lines) > 1:
                        profile_data['headline'] = lines[1][:200]
                    print(f"   ✓ Extracted from page text")
                except:
                    pass
            
            # Build text content
            text_parts = []
            if profile_data['name']:
                text_parts.append(f"Name: {profile_data['name']}")
            if profile_data['headline']:
                text_parts.append(f"Headline: {profile_data['headline']}")
            if profile_data['location']:
                text_parts.append(f"Location: {profile_data['location']}")
            if profile_data['about']:
                text_parts.append(f"About: {profile_data['about']}")
            
            profile_data['text_content'] = "\n".join(text_parts)
            
            # Check if we got something useful
            if profile_data['name'] or profile_data['headline']:
                print("✅ Fallback scraping completed!")
                print(f"   Name: {profile_data['name'] or 'N/A'}")
                print(f"   Headline: {profile_data['headline'][:50] if profile_data['headline'] else 'N/A'}...")
                return profile_data
            else:
                print("⚠️ Fallback scraping got minimal data")
                return profile_data
            
        except Exception as e:
            print(f"❌ Fallback scraping also failed: {e}")
            return {
                'success': False,
                'error': f"Fallback scraping failed: {str(e)}"
            }
    
    def close(self):
        if self.driver:
            try:
                self.driver.quit()
                print("🔒 Browser closed")
            except Exception:
                pass
            finally:
                self.driver = None
                self.logged_in = False
