"""Web scraper for extracting information from public web pages."""
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import re
from urllib.parse import urljoin, urlparse


class WebScraper:
    """General-purpose web scraper for public information."""
    
    def __init__(self, timeout: int = 10):
        """
        Initialize web scraper.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def scrape_url(self, url: str) -> Dict[str, any]:
        """
        Scrape a URL and extract relevant information.
        
        Args:
            url: URL to scrape
            
        Returns:
            Dictionary with extracted information
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic information
            data = {
                'url': url,
                'title': self._extract_title(soup),
                'description': self._extract_description(soup),
                'text_content': self._extract_text(soup),
                'headings': self._extract_headings(soup),
                'links': self._extract_links(soup, url),
                'meta_info': self._extract_meta(soup),
                'success': True
            }
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Error scraping {url}: {e}")
            return {
                'url': url,
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            print(f"Unexpected error scraping {url}: {e}")
            return {
                'url': url,
                'success': False,
                'error': str(e)
            }
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        
        h1_tag = soup.find('h1')
        if h1_tag:
            return h1_tag.get_text().strip()
        
        return ""
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract page description."""
        # Try meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            return meta_desc.get('content').strip()
        
        # Try og:description
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc and og_desc.get('content'):
            return og_desc.get('content').strip()
        
        # Try first paragraph
        first_p = soup.find('p')
        if first_p:
            return first_p.get_text().strip()[:200]
        
        return ""
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """Extract main text content."""
        # Remove script and style elements
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Limit length
        return text[:5000]
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[str]:
        """Extract all headings."""
        headings = []
        for tag in ['h1', 'h2', 'h3', 'h4']:
            for heading in soup.find_all(tag):
                text = heading.get_text().strip()
                if text:
                    headings.append(text)
        return headings[:20]  # Limit to first 20
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract links from page."""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            text = a_tag.get_text().strip()
            
            # Make absolute URL
            absolute_url = urljoin(base_url, href)
            
            if text and absolute_url.startswith('http'):
                links.append({
                    'text': text,
                    'url': absolute_url
                })
        
        return links[:50]  # Limit to first 50
    
    def _extract_meta(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract meta information."""
        meta_info = {}
        
        # Common meta tags
        meta_tags = [
            ('author', 'name'),
            ('keywords', 'name'),
            ('og:title', 'property'),
            ('og:type', 'property'),
            ('og:image', 'property'),
            ('twitter:card', 'name'),
            ('twitter:site', 'name'),
        ]
        
        for tag_name, attr_type in meta_tags:
            tag = soup.find('meta', attrs={attr_type: tag_name})
            if tag and tag.get('content'):
                meta_info[tag_name] = tag.get('content')
        
        return meta_info
    
    def search_google(self, query: str, num_results: int = 5) -> List[Dict[str, str]]:
        """
        Search Google and return top results.
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of result dictionaries with title, url, snippet
        """
        try:
            # Note: This is a simple approach. For production, use Google Custom Search API
            search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
            response = requests.get(search_url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # Extract search results (Google's structure may change)
            for g in soup.find_all('div', class_='g')[:num_results]:
                title_tag = g.find('h3')
                link_tag = g.find('a')
                snippet_tag = g.find('div', class_=['VwiC3b', 'yXK7lf'])
                
                if title_tag and link_tag:
                    title = title_tag.get_text()
                    url = link_tag.get('href', '')
                    snippet = snippet_tag.get_text() if snippet_tag else ""
                    
                    if url.startswith('http'):
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet
                        })
            
            return results
            
        except Exception as e:
            print(f"Error searching Google: {e}")
            return []
    
    def extract_person_info(self, text: str) -> Dict[str, any]:
        """
        Extract person-related information from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with extracted person information
        """
        info = {
            'companies': [],
            'titles': [],
            'skills': [],
            'locations': [],
            'education': [],
            'achievements': []
        }
        
        # Common job titles
        title_patterns = [
            r'\b(CEO|CTO|CFO|COO|VP|Director|Manager|Engineer|Developer|Designer|Analyst|Consultant)\b',
            r'\b(Senior|Junior|Lead|Principal|Staff|Chief)\s+\w+',
        ]
        
        for pattern in title_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            info['titles'].extend(set(matches))
        
        # Common skills/technologies
        skill_keywords = ['Python', 'JavaScript', 'AI', 'Machine Learning', 'Cloud', 'AWS', 'Azure', 
                         'Docker', 'Kubernetes', 'React', 'Angular', 'Vue', 'Node.js', 'Django',
                         'Leadership', 'Management', 'Strategy', 'Sales', 'Marketing']
        
        for skill in skill_keywords:
            if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                info['skills'].append(skill)
        
        # Education keywords
        edu_keywords = ['University', 'College', 'Bachelor', 'Master', 'PhD', 'MBA', 'degree']
        for keyword in edu_keywords:
            pattern = rf'\b{keyword}\s+[\w\s]{{0,50}}\b'
            matches = re.findall(pattern, text, re.IGNORECASE)
            info['education'].extend(matches[:3])
        
        return info
