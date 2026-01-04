import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs

class WhoogleSearch:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url

    def search(self, query, limit=3):
        print(f"--- Searching Whoogle for: {query} ---")
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            # Send query to Whoogle
            response = requests.get(f"{self.base_url}/search", params={"q": query}, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            links = []
            # Whoogle results are typically in <a> tags
            for a in soup.find_all('a', href=True):
                url = a['href']
                
                # Extract real URL from Whoogle/Google redirect
                if url.startswith('/url?q='):
                    url = parse_qs(urlparse(url).query).get('q', [None])[0]
                
                if url and url.startswith('http'):
                    domain = urlparse(url).netloc.lower()
                    # Filter social media and search engines
                    blacklist = ['google', 'whoogle', 'instagram', 'facebook', 'pinterest', 'youtube', 'twitter']
                    if not any(x in domain for x in blacklist):
                        if url not in links:
                            links.append(url)
                
                if len(links) >= limit:
                    break
            
            print(f"Verified Source URLs: {links}")
            return links
        except Exception as e:
            print(f"Search Error: {e}")
            return []