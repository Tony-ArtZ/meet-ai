"""Smart web scraper that uses multiple strategies to avoid detection."""
import requests
from requests_html import HTMLSession
from typing import Dict, List, Optional
import time
import re
from urllib.parse import quote_plus


class SmartScraper:
    """
    Intelligent web scraper that:
    1. Uses requests-html for JavaScript rendering
    2. Avoids detection with realistic headers
    3. Falls back gracefully when blocked
    4. Provides useful data even with limited access
    """
    
    def __init__(self, timeout: int = 10):
        """Initialize smart scraper."""
        self.timeout = timeout
        self.session = HTMLSession()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def search_person_alternative(self, name: str, company: Optional[str] = None) -> List[Dict]:
        """
        Search for person using alternative search engines and methods.
        
        Uses:
        1. DuckDuckGo (no rate limiting)
        2. Bing
        3. Direct domain searches (GitHub, Medium, etc.)
        """
        results = []
        
        # Try DuckDuckGo first (less restrictive)
        results.extend(self._search_duckduckgo(name, company))
        
        # Search specific platforms
        results.extend(self._search_github(name))
        results.extend(self._search_medium(name))
        
        return results[:10]  # Return top 10
    
    def _search_duckduckgo(self, name: str, company: Optional[str] = None) -> List[Dict]:
        """Search DuckDuckGo (doesn't block as aggressively as Google)."""
        results = []
        
        try:
            query = name
            if company:
                query += f" {company}"
            
            # DuckDuckGo HTML search
            url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            
            print(f"Searching DuckDuckGo: {query}")
            response = self.session.get(url, headers=self.headers, timeout=self.timeout)
            
            if response.status_code == 200:
                # Parse DuckDuckGo results
                links = response.html.find('.result__a')
                
                for link in links[:5]:
                    try:
                        href = link.attrs.get('href', '')
                        if href.startswith('//duckduckgo.com/l/'):
                            # Extract actual URL from DuckDuckGo redirect
                            import urllib.parse
                            parsed = urllib.parse.urlparse(href)
                            params = urllib.parse.parse_qs(parsed.query)
                            actual_url = params.get('uddg', [''])[0]
                            if actual_url:
                                href = actual_url
                        
                        title = link.text
                        
                        if href and title:
                            results.append({
                                'url': href,
                                'title': title,
                                'snippet': '',
                                'source': 'duckduckgo'
                            })
                    except Exception as e:
                        continue
                
                print(f"✓ Found {len(results)} results from DuckDuckGo")
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
        
        return results
    
    def _search_github(self, name: str) -> List[Dict]:
        """Search GitHub for user."""
        results = []
        
        try:
            # GitHub search
            query = name.replace(' ', '+')
            url = f"https://github.com/search?q={query}&type=users"
            
            print(f"Searching GitHub: {name}")
            response = self.session.get(url, headers=self.headers, timeout=self.timeout)
            
            if response.status_code == 200:
                # Look for user links
                users = response.html.find('.user-list-item')
                
                for user in users[:3]:
                    try:
                        link = user.find('a.mr-1', first=True)
                        if link:
                            username = link.attrs.get('href', '').strip('/')
                            if username:
                                results.append({
                                    'url': f"https://github.com/{username}",
                                    'title': f"GitHub: {username}",
                                    'snippet': 'GitHub profile',
                                    'source': 'github'
                                })
                    except:
                        continue
                
                print(f"✓ Found {len(results)} GitHub profiles")
        
        except Exception as e:
            print(f"GitHub search error: {e}")
        
        return results
    
    def _search_medium(self, name: str) -> List[Dict]:
        """Search Medium for author."""
        results = []
        
        try:
            # Medium search
            query = name.replace(' ', '-').lower()
            url = f"https://medium.com/@{query}"
            
            print(f"Checking Medium: {name}")
            response = self.session.get(url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                results.append({
                    'url': url,
                    'title': f"Medium: @{query}",
                    'snippet': 'Medium profile',
                    'source': 'medium'
                })
                print(f"✓ Found Medium profile")
        
        except Exception as e:
            pass  # Medium profile might not exist
        
        return results
    
    def scrape_url_smart(self, url: str) -> Dict:
        """
        Scrape URL with JavaScript rendering support.
        """
        try:
            print(f"Scraping: {url[:60]}...")
            
            response = self.session.get(url, headers=self.headers, timeout=self.timeout)
            
            if response.status_code != 200:
                return {
                    'url': url,
                    'success': False,
                    'error': f'HTTP {response.status_code}'
                }
            
            # Render JavaScript (if needed)
            if 'javascript' in response.text.lower()[:500]:
                try:
                    response.html.render(timeout=8, sleep=1)
                except:
                    pass  # Continue without rendering if it fails
            
            # Extract information
            data = {
                'url': url,
                'title': self._extract_title(response),
                'description': self._extract_description(response),
                'text_content': self._extract_text(response),
                'headings': self._extract_headings(response),
                'links': [],
                'success': True
            }
            
            print(f"✓ Scraped successfully ({len(data['text_content'])} chars)")
            return data
            
        except Exception as e:
            print(f"✗ Error: {str(e)[:50]}")
            return {
                'url': url,
                'success': False,
                'error': str(e)
            }
    
    def _extract_title(self, response) -> str:
        """Extract page title."""
        try:
            title = response.html.find('title', first=True)
            if title:
                return title.text
            
            h1 = response.html.find('h1', first=True)
            if h1:
                return h1.text
        except:
            pass
        return ""
    
    def _extract_description(self, response) -> str:
        """Extract description."""
        try:
            # Try meta description
            meta = response.html.find('meta[name="description"]', first=True)
            if meta:
                return meta.attrs.get('content', '')
            
            # Try og:description
            og_meta = response.html.find('meta[property="og:description"]', first=True)
            if og_meta:
                return og_meta.attrs.get('content', '')
            
            # First paragraph
            p = response.html.find('p', first=True)
            if p:
                return p.text[:200]
        except:
            pass
        return ""
    
    def _extract_text(self, response) -> str:
        """Extract main text content."""
        try:
            # Get all text
            text = response.html.text
            
            # Clean up
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = ' '.join(lines)
            
            return text[:5000]  # Limit to 5000 chars
        except:
            return ""
    
    def _extract_headings(self, response) -> List[str]:
        """Extract headings."""
        headings = []
        try:
            for tag in ['h1', 'h2', 'h3']:
                for heading in response.html.find(tag):
                    text = heading.text.strip()
                    if text:
                        headings.append(text)
            return headings[:20]
        except:
            return []
    
    def scrape_linkedin_basic(self, linkedin_url: str) -> Dict:
        """
        Basic LinkedIn scraping (public profile only).
        Note: LinkedIn heavily restricts scraping. This only works for very public profiles.
        """
        try:
            print(f"Attempting LinkedIn scrape (public access): {linkedin_url}")
            
            response = self.session.get(linkedin_url, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                # Extract what we can from public view
                data = {
                    'url': linkedin_url,
                    'name': '',
                    'headline': '',
                    'about': '',
                    'success': True
                }
                
                # Try to extract name from title
                title = response.html.find('title', first=True)
                if title:
                    title_text = title.text
                    # LinkedIn format: "Name | LinkedIn"
                    if '|' in title_text:
                        data['name'] = title_text.split('|')[0].strip()
                
                # Extract visible text
                text = response.html.text
                data['text_content'] = text[:2000]
                
                print("✓ Basic LinkedIn data extracted")
                return data
            else:
                print(f"⚠️ LinkedIn returned status {response.status_code}")
                return {
                    'url': linkedin_url,
                    'success': False,
                    'error': f'Access denied ({response.status_code})'
                }
                
        except Exception as e:
            print(f"❌ LinkedIn scraping error: {e}")
            return {
                'url': linkedin_url,
                'success': False,
                'error': str(e)
            }
    
    def close(self):
        """Close session."""
        try:
            self.session.close()
        except:
            pass
