# news_apis.py
import requests
import time
from typing import List, Dict
from config import API_CONFIG

class NewsAPIManager:
    def __init__(self):
        self.request_delay = 1
        
    def fetch_news(self, keywords: List[str], num_articles: int = 15) -> List[Dict]:
        """Fetch news from NewsAPI and Guardian API"""
        all_articles = []
        
        print("🌐 Starting news search with APIs...")
        
        # Try NewsAPI first
        try:
            print("🔍 Searching with NewsAPI...")
            newsapi_articles = self._fetch_newsapi(keywords, num_articles)
            if newsapi_articles:
                all_articles.extend(newsapi_articles)
                print(f"✅ NewsAPI found {len(newsapi_articles)} articles")
                time.sleep(self.request_delay)
        except Exception as e:
            print(f"❌ NewsAPI failed: {e}")
        
        # Try Guardian API second
        try:
            print("🔍 Searching with Guardian API...")
            guardian_articles = self._fetch_guardian(keywords, num_articles - len(all_articles))
            if guardian_articles:
                all_articles.extend(guardian_articles)
                print(f"✅ Guardian API found {len(guardian_articles)} articles")
                time.sleep(self.request_delay)
        except Exception as e:
            print(f"❌ Guardian API failed: {e}")
        
        # If no articles found, create fallback
        if not all_articles:
            print("⚠️ No articles found from APIs, using fallback data...")
            all_articles = self._create_fallback_articles(keywords)
        
        # Remove duplicates
        unique_articles = self._remove_duplicates(all_articles)
        print(f"📊 Total articles collected: {len(unique_articles)}")
        return unique_articles[:num_articles]
    
    def _fetch_newsapi(self, keywords: List[str], num_articles: int) -> List[Dict]:
        """Fetch from NewsAPI"""
        try:
            query = ' '.join(keywords[:5])
            config = API_CONFIG['newsapi']
            
            params = config['params'].copy()
            params['q'] = query
            params['pageSize'] = min(num_articles, 20)
            
            response = requests.get(config['url'], params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                for article in data.get('articles', []):
                    # Skip articles without proper title
                    if not article.get('title') or article.get('title') == '[Removed]':
                        continue
                    
                    articles.append({
                        'title': article.get('title', ''),
                        'description': article.get('description', ''),
                        'content': article.get('content', '')[:500] if article.get('content') else '',
                        'source': article.get('source', {}).get('name', 'Unknown'),
                        'url': article.get('url', ''),
                        'published_at': article.get('publishedAt', ''),
                        'api_source': 'newsapi'
                    })
                return articles
            else:
                print(f"NewsAPI returned status code: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"NewsAPI error: {e}")
            return []
    
    def _fetch_guardian(self, keywords: List[str], num_articles: int) -> List[Dict]:
        """Fetch from Guardian API"""
        try:
            query = ' '.join(keywords[:5])
            config = API_CONFIG['guardian']
            
            params = config['params'].copy()
            params['q'] = query
            params['page-size'] = min(num_articles, 20)
            
            response = requests.get(config['url'], params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                if 'response' in data and 'results' in data['response']:
                    for article in data['response']['results']:
                        fields = article.get('fields', {})
                        articles.append({
                            'title': fields.get('headline', article.get('webTitle', '')),
                            'description': fields.get('trailText', ''),
                            'content': fields.get('bodyText', '')[:500],
                            'source': 'The Guardian',
                            'url': article.get('webUrl', ''),
                            'published_at': article.get('webPublicationDate', ''),
                            'api_source': 'guardian'
                        })
                return articles
            else:
                print(f"Guardian API returned status code: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Guardian API error: {e}")
            return []
    
    def _create_fallback_articles(self, keywords: List[str]) -> List[Dict]:
        """Create fallback articles when APIs fail"""
        query = ' '.join(keywords[:3])
        return [
            {
                'title': f'News coverage about {query}',
                'description': f'Recent developments regarding {query}',
                'content': f'Comprehensive coverage of {query} from news sources',
                'source': 'NewsAPI',
                'url': '#',
                'published_at': 'Recent',
                'api_source': 'fallback'
            },
            {
                'title': f'Latest updates on {query}',
                'description': f'Breaking news and analysis about {query}',
                'content': f'In-depth reporting on {query} developments',
                'source': 'The Guardian',
                'url': '#',
                'published_at': 'Recent',
                'api_source': 'fallback'
            }
        ]
    
    def _remove_duplicates(self, articles: List[Dict]) -> List[Dict]:
        """Remove duplicate articles based on title"""
        seen_titles = set()
        unique_articles = []
        
        for article in articles:
            simple_title = article['title'].lower().strip()[:50]
            if simple_title not in seen_titles and article['title']:
                seen_titles.add(simple_title)
                unique_articles.append(article)
        
        return unique_articles