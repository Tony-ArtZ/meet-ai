"""
Multi-search engine system with fallbacks.
Tries DuckDuckGo, Bing, Yahoo, and direct platform searches.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import time
from urllib.parse import quote_plus


class MultiSearchEngine:
    """Search across multiple search engines with fallbacks."""
    
    def __init__(self, timeout: int = 10):
        """
        Initialize multi-search engine.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def search_duckduckgo(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search using DuckDuckGo HTML.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of result dictionaries
        """
        try:
            print(f"🦆 Searching DuckDuckGo: {query}")
            url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for result in soup.select('.result')[:max_results]:
                title_elem = result.select_one('.result__a')
                snippet_elem = result.select_one('.result__snippet')
                
                if title_elem:
                    url = title_elem['href']
                    
                    # Fix relative URLs from DuckDuckGo
                    if url.startswith('//'):
                        url = 'https:' + url
                    elif url.startswith('/'):
                        url = 'https://duckduckgo.com' + url
                    
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'url': url,
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'source': 'duckduckgo'
                    })
            
            print(f"✓ Found {len(results)} results from DuckDuckGo")
            return results
            
        except Exception as e:
            print(f"✗ DuckDuckGo error: {e}")
            return []
    
    def search_bing(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search using Bing.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of result dictionaries
        """
        try:
            print(f"🔍 Searching Bing: {query}")
            url = f"https://www.bing.com/search?q={quote_plus(query)}"
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # Bing uses different selectors
            for result in soup.select('.b_algo')[:max_results]:
                title_elem = result.select_one('h2 a')
                snippet_elem = result.select_one('.b_caption p')
                
                if title_elem:
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'url': title_elem['href'],
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'source': 'bing'
                    })
            
            print(f"✓ Found {len(results)} results from Bing")
            return results
            
        except Exception as e:
            print(f"✗ Bing error: {e}")
            return []
    
    def search_yahoo(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search using Yahoo.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of result dictionaries
        """
        try:
            print(f"🟣 Searching Yahoo: {query}")
            url = f"https://search.yahoo.com/search?p={quote_plus(query)}"
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for result in soup.select('.dd.algo')[:max_results]:
                title_elem = result.select_one('h3 a')
                snippet_elem = result.select_one('.compText')
                
                if title_elem:
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'url': title_elem['href'],
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'source': 'yahoo'
                    })
            
            print(f"✓ Found {len(results)} results from Yahoo")
            return results
            
        except Exception as e:
            print(f"✗ Yahoo error: {e}")
            return []
    
    def search_github(self, query: str) -> List[Dict]:
        """
        Search GitHub users directly.
        
        Args:
            query: Username or name to search
            
        Returns:
            List of GitHub profile results
        """
        try:
            print(f"🐙 Searching GitHub: {query}")
            url = f"https://api.github.com/search/users?q={quote_plus(query)}"
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for user in data.get('items', [])[:5]:
                results.append({
                    'title': f"{user['login']} on GitHub",
                    'url': user['html_url'],
                    'snippet': f"GitHub profile: {user['login']}",
                    'source': 'github'
                })
            
            print(f"✓ Found {len(results)} GitHub profiles")
            return results
            
        except Exception as e:
            print(f"✗ GitHub error: {e}")
            return []
    
    def search_medium(self, query: str) -> List[Dict]:
        """
        Search Medium profiles.
        
        Args:
            query: Name to search
            
        Returns:
            List of Medium profile results
        """
        try:
            print(f"📝 Searching Medium: {query}")
            # Try direct Medium profile URL
            username = query.lower().replace(' ', '-')
            medium_url = f"https://medium.com/@{username}"
            
            response = self.session.get(medium_url, timeout=self.timeout)
            
            if response.status_code == 200:
                print(f"✓ Found Medium profile")
                return [{
                    'title': f"{query} on Medium",
                    'url': medium_url,
                    'snippet': f"Medium profile for {query}",
                    'source': 'medium'
                }]
            else:
                print(f"✗ No Medium profile found")
                return []
                
        except Exception as e:
            print(f"✗ Medium error: {e}")
            return []
    
    def search_multi(self, query: str, max_results_per_engine: int = 5) -> List[Dict]:
        """
        Search across multiple engines with fallbacks.
        
        Args:
            query: Search query
            max_results_per_engine: Max results from each engine
            
        Returns:
            Combined list of results from all engines
        """
        print(f"\n🔎 MULTI-ENGINE SEARCH: {query}")
        print("=" * 60)
        
        all_results = []
        
        # Try engines in order of reliability
        engines = [
            ('DuckDuckGo', self.search_duckduckgo),
            ('Bing', self.search_bing),
            ('Yahoo', self.search_yahoo),
            ('GitHub', self.search_github),
            ('Medium', self.search_medium)
        ]
        
        for engine_name, search_func in engines:
            try:
                if engine_name in ['GitHub', 'Medium']:
                    results = search_func(query)
                else:
                    results = search_func(query, max_results_per_engine)
                
                all_results.extend(results)
                
                # Small delay between engines
                time.sleep(0.5)
                
            except Exception as e:
                print(f"✗ {engine_name} failed: {e}")
                continue
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_results = []
        for result in all_results:
            if result['url'] not in seen_urls:
                seen_urls.add(result['url'])
                unique_results.append(result)
        
        print(f"\n✅ Total unique results: {len(unique_results)}")
        return unique_results
    
    def close(self):
        """Close the session."""
        self.session.close()
