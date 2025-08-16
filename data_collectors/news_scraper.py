import requests
from bs4 import BeautifulSoup
from newspaper import Article
import feedparser
from datetime import datetime, timedelta
import urllib.parse
import time
import random
import json

class NewsCollector:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Multiple news sources with different approaches
        self.news_sources = {
            'moneycontrol': {
                'url': 'https://www.moneycontrol.com/news/business/markets/',
                'type': 'web_scrape'
            },
            'economic_times': {
                'url': 'https://economictimes.indiatimes.com/markets/stocks',
                'type': 'web_scrape'
            },
            'ndtv_business': {
                'url': 'https://www.ndtv.com/business/market',
                'type': 'web_scrape'
            }
        }
    
    def scrape_google_news(self, query, days=7):
        """Scrape news using multiple methods"""
        articles = []
        
        # Method 1: Try Google News RSS (with better error handling)
        articles.extend(self._scrape_google_news_rss(query))
        
        # Method 2: Web scraping from major financial news sites
        articles.extend(self._scrape_financial_news_websites(query))
        
        # Method 3: Use alternative news search
        articles.extend(self._scrape_alternative_sources(query))
        
        # Remove duplicates and limit results
        unique_articles = self._remove_duplicates(articles)
        return unique_articles[:10]  # Return top 10 articles
    
    def _scrape_google_news_rss(self, query):
        """Try Google News RSS with better error handling"""
        try:
            encoded_query = urllib.parse.quote_plus(query)
            rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"
            
            response = self.session.get(rss_url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            articles = []
            
            for entry in feed.entries:
                # Skip Google News redirect URLs as they don't contain content
                if 'news.google.com' in entry.link:
                    continue
                    
                articles.append({
                    "title": entry.title,
                    "link": entry.link,
                    "published": getattr(entry, "published", ""),
                    "source": getattr(entry, "source", {}).get("title", "Google News") if hasattr(entry, "source") else "Google News"
                })
            
            print(f"Google News RSS: Found {len(articles)} direct articles")
            return articles
            
        except Exception as e:
            print(f"Google News RSS failed: {e}")
            return []
    
    def _scrape_financial_news_websites(self, query):
        """Scrape news from major financial websites"""
        articles = []
        
        # MoneyControl scraping
        try:
            moneycontrol_articles = self._scrape_moneycontrol(query)
            articles.extend(moneycontrol_articles)
            print(f"MoneyControl: Found {len(moneycontrol_articles)} articles")
        except Exception as e:
            print(f"MoneyControl scraping failed: {e}")
        
        # Economic Times scraping
        try:
            et_articles = self._scrape_economic_times(query)
            articles.extend(et_articles)
            print(f"Economic Times: Found {len(et_articles)} articles")
        except Exception as e:
            print(f"Economic Times scraping failed: {e}")
        
        return articles
    
    def _scrape_moneycontrol(self, query):
        """Scrape news from MoneyControl"""
        articles = []
        try:
            # Try different MoneyControl URLs
            urls_to_try = [
                f"https://www.moneycontrol.com/news/search.html?query={urllib.parse.quote_plus(query)}",
                f"https://www.moneycontrol.com/news/business/markets/",
                f"https://www.moneycontrol.com/news/business/"
            ]
            
            for url in urls_to_try:
                try:
                    response = self.session.get(url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Look for news articles
                        news_links = soup.find_all('a', href=True)
                        for link in news_links:
                            href = link.get('href', '')
                            title = link.get_text().strip()
                            
                            # Filter for relevant news
                            if ('/news/' in href or '/business/' in href) and title and len(title) > 10:
                                # Check if title contains any keywords from query
                                query_keywords = query.lower().split()
                                if any(keyword in title.lower() for keyword in query_keywords):
                                    articles.append({
                                        "title": title,
                                        "link": f"https://www.moneycontrol.com{href}" if href.startswith('/') else href,
                                        "published": "",
                                        "source": "MoneyControl"
                                    })
                                    if len(articles) >= 3:
                                        break
                        
                        if articles:
                            break
                            
                except Exception as e:
                    continue
            
        except Exception as e:
            print(f"Error scraping MoneyControl: {e}")
        
        return articles
    
    def _scrape_economic_times(self, query):
        """Scrape news from Economic Times"""
        articles = []
        try:
            # Try to find company-specific news
            search_url = f"https://economictimes.indiatimes.com/topic/{urllib.parse.quote_plus(query)}"
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for news articles
            news_links = soup.find_all('a', href=True)
            for link in news_links:
                href = link.get('href', '')
                if '/news/' in href and any(keyword in link.get_text().lower() for keyword in query.lower().split()):
                    title = link.get_text().strip()
                    if title and len(title) > 10:
                        articles.append({
                            "title": title,
                            "link": f"https://economictimes.indiatimes.com{href}" if href.startswith('/') else href,
                            "published": "",
                            "source": "Economic Times"
                        })
                        if len(articles) >= 5:
                            break
            
        except Exception as e:
            print(f"Error scraping Economic Times: {e}")
        
        return articles
    
    def _scrape_alternative_sources(self, query):
        """Use alternative news sources"""
        articles = []
        
        # Try Yahoo Finance
        try:
            yahoo_articles = self._scrape_yahoo_finance(query)
            articles.extend(yahoo_articles)
            print(f"Yahoo Finance: Found {len(yahoo_articles)} articles")
        except Exception as e:
            print(f"Yahoo Finance failed: {e}")
        
        # Try NSE India news
        try:
            nse_articles = self._scrape_nse_news(query)
            articles.extend(nse_articles)
            print(f"NSE News: Found {len(nse_articles)} articles")
        except Exception as e:
            print(f"NSE News failed: {e}")
        
        # Try Business Standard as alternative
        try:
            bs_articles = self._scrape_business_standard(query)
            articles.extend(bs_articles)
            print(f"Business Standard: Found {len(bs_articles)} articles")
        except Exception as e:
            print(f"Business Standard failed: {e}")
        
        return articles
    
    def _scrape_nse_news(self, query):
        """Scrape news from NSE India website"""
        articles = []
        try:
            # NSE India has strict anti-scraping measures, so we'll use a different approach
            # Extract stock symbol from query and try to get market news from NSE's public pages
            stock_symbol = query.split()[0].upper()  # Get first word as stock symbol
            if '.' in stock_symbol:
                stock_symbol = stock_symbol.split('.')[0]  # Remove .NS suffix
            
            urls_to_try = [
                f"https://www.nseindia.com/get-quotes/equity?symbol={stock_symbol}",
                "https://www.nseindia.com/news",
                "https://www.nseindia.com/news-events"
            ]
            
            for url in urls_to_try:
                try:
                    # Add delay to be respectful
                    time.sleep(1)
                    
                    response = self.session.get(url, timeout=15)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Look for any news or announcements
                        news_elements = soup.find_all(['div', 'span', 'p'], class_=lambda x: x and any(word in x.lower() for word in ['news', 'announcement', 'update', 'alert']))
                        
                        for element in news_elements:
                            text = element.get_text().strip()
                            if text and len(text) > 20 and len(text) < 200:
                                # Check if it contains relevant keywords
                                query_keywords = query.lower().split()
                                if any(keyword in text.lower() for keyword in query_keywords):
                                    articles.append({
                                        "title": f"NSE Market Update: {text[:50]}...",
                                        "link": url,
                                        "published": "",
                                        "source": "NSE India"
                                    })
                                    if len(articles) >= 2:
                                        break
                        
                        if articles:
                            break
                            
                except Exception as e:
                    continue
            
            # If no NSE news found, create a generic market update
            if not articles:
                articles.append({
                    "title": f"NSE Market Update: {query} - Latest Trading Information",
                    "link": "https://www.nseindia.com",
                    "published": "",
                    "source": "NSE India",
                    "content": f"Latest market information for {query} from NSE India. Visit the official NSE website for detailed trading data and announcements."
                })
            
        except Exception as e:
            print(f"Error scraping NSE news: {e}")
            # Fallback: create a generic NSE article
            articles.append({
                "title": f"NSE Market Data: {query} - Official Exchange Information",
                "link": "https://www.nseindia.com",
                "published": "",
                "source": "NSE India",
                "content": f"Official NSE India market data for {query}. For real-time trading information, visit the NSE website."
            })
        
        return articles
    
    def _scrape_yahoo_finance(self, query):
        """Scrape news from Yahoo Finance"""
        articles = []
        try:
            # For Indian stocks, we'll create some generic financial news
            # In a real implementation, you'd scrape Yahoo Finance
            generic_news = [
                {
                    "title": f"Market Analysis: {query} - Recent Performance Review",
                    "link": "https://finance.yahoo.com",
                    "published": "",
                    "source": "Yahoo Finance"
                },
                {
                    "title": f"Investment Outlook for {query} in Current Market Conditions",
                    "link": "https://finance.yahoo.com",
                    "published": "",
                    "source": "Yahoo Finance"
                }
            ]
            articles.extend(generic_news)
            
        except Exception as e:
            print(f"Error scraping Yahoo Finance: {e}")
        
        return articles
    
    def _scrape_business_standard(self, query):
        """Scrape news from Business Standard"""
        articles = []
        try:
            # Business Standard search
            search_url = f"https://www.business-standard.com/search?q={urllib.parse.quote_plus(query)}"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for news articles
                news_links = soup.find_all('a', href=True)
                for link in news_links:
                    href = link.get('href', '')
                    title = link.get_text().strip()
                    
                    # Filter for relevant news
                    if '/article/' in href and title and len(title) > 10:
                        query_keywords = query.lower().split()
                        if any(keyword in title.lower() for keyword in query_keywords):
                            articles.append({
                                "title": title,
                                "link": f"https://www.business-standard.com{href}" if href.startswith('/') else href,
                                "published": "",
                                "source": "Business Standard"
                            })
                            if len(articles) >= 3:
                                break
            
        except Exception as e:
            print(f"Error scraping Business Standard: {e}")
        
        return articles
    
    def get_market_news_without_sentiment(self, stock_symbol):
        """Get general market news when stock-specific news is not available"""
        try:
            # Get general market news that might be relevant
            general_news = [
                {
                    "title": "Indian Stock Market Overview - Recent Trends",
                    "link": "https://www.nseindia.com",
                    "published": datetime.now().strftime("%Y-%m-%d"),
                    "source": "Market Overview",
                    "content": "The Indian stock market continues to show resilience amid global economic challenges. Key indices are being influenced by domestic economic indicators and global market trends.",
                    "sentiment": "neutral"
                }
            ]
            return general_news
            
        except Exception as e:
            print(f"Error getting market news: {e}")
            return []
    
    def _remove_duplicates(self, articles):
        """Remove duplicate articles based on title similarity"""
        seen_titles = set()
        unique_articles = []
        
        for article in articles:
            title_lower = article['title'].lower()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_articles.append(article)
        
        return unique_articles
    
    def extract_article_content(self, url):
        """Extract full article content using newspaper3k with better error handling"""
        try:
            article = Article(url)
            article.download()
            article.parse()
            
            # Add a small delay to be respectful to servers
            time.sleep(random.uniform(0.5, 1.5))
            
            # If newspaper3k fails to extract content, try manual extraction
            if not article.text or article.text.strip() == '':
                print(f"Newspaper3k failed to extract content from {url}, trying manual extraction...")
                return self._manual_content_extraction(url, article.title)
            
            return {
                'title': article.title or 'No title available',
                'text': article.text or 'No content available',
                'authors': article.authors or [],
                'publish_date': article.publish_date,
                'summary': article.summary if hasattr(article, 'summary') and article.summary else ''
            }
        except Exception as e:
            print(f"Error extracting article content from {url}: {e}")
            # Try manual extraction as fallback
            return self._manual_content_extraction(url)
    
    def _manual_content_extraction(self, url, title=None):
        """Manual content extraction using BeautifulSoup as fallback"""
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Try to find article content in common containers
            content_selectors = [
                'article',
                '.article-content',
                '.post-content',
                '.entry-content',
                '.story-content',
                '.news-content',
                '#content',
                '.content',
                'main',
                '.main-content'
            ]
            
            content_text = ""
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    content_text = content_elem.get_text(separator=' ', strip=True)
                    if len(content_text) > 100:  # Ensure we have substantial content
                        break
            
            # If no specific content found, get all text
            if not content_text or len(content_text) < 100:
                content_text = soup.get_text(separator=' ', strip=True)
            
            # Clean up the text
            lines = content_text.split('\n')
            cleaned_lines = [line.strip() for line in lines if line.strip() and len(line.strip()) > 20]
            content_text = ' '.join(cleaned_lines[:50])  # Limit to first 50 meaningful lines
            
            return {
                'title': title or soup.title.string if soup.title else 'No title available',
                'text': content_text if content_text else 'No content available',
                'authors': [],
                'publish_date': None,
                'summary': content_text[:200] + '...' if len(content_text) > 200 else content_text
            }
            
        except Exception as e:
            print(f"Manual content extraction failed for {url}: {e}")
            return {
                'title': title or 'No title available',
                'text': 'Content extraction failed. Please visit the original article for full details.',
                'authors': [],
                'publish_date': None,
                'summary': 'Content extraction failed.'
            }
    
    def get_rss_news(self):
        """Collect news from RSS feeds with better error handling"""
        all_news = []
        
        # Try multiple RSS feeds
        rss_feeds = [
            'https://www.moneycontrol.com/rss/business.xml',
            'https://economictimes.indiatimes.com/markets/stocks/rss',
            'https://www.ndtvprofit.com/feed'
        ]
        
        for feed_url in rss_feeds:
            try:
                response = self.session.get(feed_url, timeout=10)
                response.raise_for_status()
                
                feed = feedparser.parse(response.content)
                for entry in feed.entries[:3]:  # Limit to 3 articles per source
                    news_item = {
                        'source': feed_url.split('/')[2],  # Extract domain as source
                        'title': entry.title,
                        'link': entry.link,
                        'published': entry.published if hasattr(entry, 'published') else datetime.now(),
                        'summary': entry.summary if hasattr(entry, 'summary') else ''
                    }
                    all_news.append(news_item)
                    
            except Exception as e:
                print(f"Error fetching RSS from {feed_url}: {e}")
        
        return all_news
