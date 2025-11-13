# src/x_crawler_alternative.py
import requests
import re
import json
import time
import random
from typing import Optional, Dict, Any

class XAlternativeCrawler:
    def __init__(self, debug_mode=True):
        self.debug_mode = debug_mode
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with realistic headers"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })
    
    def crawl_with_rapidapi(self, username: str) -> Optional[Dict[str, Any]]:
        """Use RapidAPI Twitter/X endpoints (if available)"""
        # This would require a RapidAPI key
        # For now, just a placeholder structure
        return None
    
    def crawl_with_webscraping_api(self, username: str) -> Optional[Dict[str, Any]]:
        """Use web scraping API services"""
        # Services like ScraperAPI, ScrapingBee, etc.
        # These handle headless browsers and anti-bot measures
        
        try:
            # Example with ScraperAPI (you'd need an API key)
            # api_url = f"http://api.scraperapi.com?api_key=YOUR_KEY&url=https://x.com/{username}"
            # response = self.session.get(api_url, timeout=30)
            
            # For now, we'll simulate this approach
            if self.debug_mode:
                print("🔧 Would use web scraping API here...")
            
            return None
            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Web scraping API failed: {e}")
            return None
    
    def crawl_with_google_cache(self, username: str) -> Optional[Dict[str, Any]]:
        """Try to get cached version from Google"""
        try:
            if self.debug_mode:
                print("🔍 Trying Google cache...")
            
            cache_url = f"https://webcache.googleusercontent.com/search?q=cache:x.com/{username}"
            response = self.session.get(cache_url, timeout=15)
            
            if response.status_code == 200 and username in response.text:
                user_data = self.extract_from_html(response.text, username)
                if user_data and any(v > 0 for k, v in user_data.items() if 'count' in k):
                    return {
                        'content': response.text,
                        'username': username,
                        'method': 'google_cache',
                        'success': True,
                        'user_data': user_data
                    }
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Google cache failed: {e}")
        
        return None
    
    def crawl_with_archive(self, username: str) -> Optional[Dict[str, Any]]:
        """Try Wayback Machine or other archives"""
        try:
            if self.debug_mode:
                print("🔍 Trying Wayback Machine...")
            
            wayback_url = f"https://web.archive.org/web/20240101/https://x.com/{username}"
            response = self.session.get(wayback_url, timeout=15)
            
            if response.status_code == 200:
                user_data = self.extract_from_html(response.text, username)
                if user_data and any(v > 0 for k, v in user_data.items() if 'count' in k):
                    return {
                        'content': response.text,
                        'username': username,
                        'method': 'wayback',
                        'success': True,
                        'user_data': user_data
                    }
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Archive failed: {e}")
        
        return None
    
    def crawl_with_public_api(self, username: str) -> Optional[Dict[str, Any]]:
        """Try to find public API endpoints"""
        try:
            if self.debug_mode:
                print("🔍 Trying public API patterns...")
            
            # Try mobile API endpoints
            endpoints = [
                f"https://api.x.com/1.1/users/show.json?screen_name={username}",
                f"https://cdn.syndication.twimg.com/widgets/followbutton/info.json?screen_names={username}",
            ]
            
            for endpoint in endpoints:
                try:
                    response = self.session.get(endpoint, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        user_data = self.parse_api_data(data, username)
                        if user_data:
                            return {
                                'content': json.dumps(data),
                                'username': username,
                                'method': 'public_api',
                                'success': True,
                                'user_data': user_data
                            }
                except:
                    continue
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Public API failed: {e}")
        
        return None
    
    def crawl_with_basic_auth(self, username: str) -> Optional[Dict[str, Any]]:
        """Try with different authentication approaches"""
        try:
            if self.debug_mode:
                print("🔍 Trying with enhanced headers...")
            
            # Enhanced headers to appear more legitimate
            enhanced_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Cache-Control': 'no-cache',
                'DNT': '1',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
            }
            
            self.session.headers.update(enhanced_headers)
            
            url = f"https://x.com/{username}"
            response = self.session.get(url, timeout=20)
            
            if response.status_code == 200:
                user_data = self.extract_from_html(response.text, username)
                if user_data and any(v > 0 for k, v in user_data.items() if 'count' in k):
                    return {
                        'content': response.text,
                        'username': username,
                        'method': 'enhanced_headers',
                        'success': True,
                        'user_data': user_data
                    }
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Enhanced headers failed: {e}")
        
        return None
    
    def extract_from_html(self, html: str, username: str) -> Dict[str, Any]:
        """Extract user data from HTML"""
        user_data = {'username': username}
        
        # Look for common patterns
        patterns = {
            'followers_count': [
                r'(\d[\d,]*)\s*Followers',
                r'Followers\s*(\d[\d,]*)',
                r'"followers_count":\s*(\d+)',
            ],
            'following_count': [
                r'(\d[\d,]*)\s*Following', 
                r'Following\s*(\d[\d,]*)',
                r'"following_count":\s*(\d+)',
            ],
            'tweet_count': [
                r'(\d[\d,]*)\s*Posts',
                r'Posts\s*(\d[\d,]*)',
                r'"statuses_count":\s*(\d+)',
            ]
        }
        
        for field, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    try:
                        count = self.parse_number(match.group(1))
                        if count > 0:
                            user_data[field] = count
                            break
                    except:
                        continue
        
        # Set defaults
        user_data.setdefault('followers_count', 0)
        user_data.setdefault('following_count', 0)
        user_data.setdefault('tweet_count', 0)
        user_data.setdefault('has_description', False)
        user_data.setdefault('is_verified', False)
        user_data.setdefault('has_default_profile', False)
        user_data.setdefault('has_default_image', False)
        
        return user_data
    
    def parse_api_data(self, data, username: str) -> Optional[Dict[str, Any]]:
        """Parse data from API responses"""
        try:
            user_data = {'username': username}
            
            # Handle different API response formats
            if isinstance(data, list) and len(data) > 0:
                data = data[0]  # Take first item if it's a list
            
            if isinstance(data, dict):
                user_data['followers_count'] = data.get('followers_count', 0)
                user_data['following_count'] = data.get('friends_count', data.get('following_count', 0))
                user_data['tweet_count'] = data.get('statuses_count', 0)
                user_data['is_verified'] = data.get('verified', False)
            
            return user_data if any(v > 0 for k, v in user_data.items() if 'count' in k) else None
            
        except:
            return None
    
    def parse_number(self, text: str) -> int:
        """Parse number from text"""
        if not text:
            return 0
            
        text = str(text).strip()
        
        # Handle K, M suffixes
        if 'K' in text.upper():
            num = re.search(r'([\d.]+)', text)
            return int(float(num.group(1)) * 1000) if num else 0
        elif 'M' in text.upper():
            num = re.search(r'([\d.]+)', text)
            return int(float(num.group(1)) * 1000000) if num else 0
        else:
            clean_text = text.replace(',', '').replace('.', '')
            try:
                return int(clean_text)
            except:
                return 0
    
    def crawl_profile(self, username: str) -> Optional[Dict[str, Any]]:
        """Main crawl method with alternative approaches"""
        if self.debug_mode:
            print(f"🔍 Starting alternative crawl for @{username}")
        
        methods = [
            self.crawl_with_public_api,
            self.crawl_with_google_cache,
            self.crawl_with_archive,
            self.crawl_with_basic_auth,
            self.crawl_with_webscraping_api,
        ]
        
        for method in methods:
            try:
                if self.debug_mode:
                    print(f"🔄 Trying {method.__name__}...")
                
                result = method(username)
                
                if result and result.get('success', False):
                    if self.debug_mode:
                        print(f"✅ {method.__name__} succeeded")
                    return result
                else:
                    if self.debug_mode:
                        print(f"❌ {method.__name__} failed")
                        
            except Exception as e:
                if self.debug_mode:
                    print(f"💥 {method.__name__} error: {e}")
                continue
        
        if self.debug_mode:
            print("💥 All alternative methods failed")
        return None
