import asyncio
import random
import time
import logging
from typing import Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
import re
import json

try:
    from crawl4ai import AsyncWebCrawler
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CRAWL4AI_AVAILABLE = False

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

class AdvancedStealthCrawler:
    def __init__(self, debug_mode=True):
        self.rate_limiter = RateLimiter()
        self.user_agent_rotator = UserAgentRotator()
        self.debug_mode = debug_mode
        
    async def crawl_twitter_profile(self, username: str) -> Optional[Dict[str, Any]]:
        """Main crawling method with advanced evasion"""
        
        await self.rate_limiter.wait()
        
        if self.debug_mode:
            print(f"🔍 Starting advanced crawl for @{username}")
        
        # Try methods - prioritize ones that handle JS detection better
        methods = []
        
        if PLAYWRIGHT_AVAILABLE:
            methods.append(self.crawl_with_playwright_stealth)
        
        methods.append(self.crawl_with_requests_stealth)
        
        if CRAWL4AI_AVAILABLE:
            methods.append(self.crawl_with_crawl4ai_stealth)
        
        for method in methods:
            try:
                if self.debug_mode:
                    print(f"🔄 Trying {method.__name__}...")
                
                result = await method(username)
                
                if result and result.get('success', False):
                    if self._has_real_data(result):
                        if self.debug_mode:
                            print(f"✅ {method.__name__} succeeded with real data")
                        return result
                    else:
                        if self.debug_mode:
                            print(f"⚠️ {method.__name__} succeeded but no real data")
                else:
                    if self.debug_mode:
                        print(f"❌ {method.__name__} failed")
                        
            except Exception as e:
                if self.debug_mode:
                    print(f"💥 {method.__name__} error: {str(e)[:100]}...")
                continue
        
        if self.debug_mode:
            print("💥 All methods failed")
        return None
    
    async def crawl_with_playwright_stealth(self, username: str) -> Optional[Dict[str, Any]]:
        """Playwright with advanced stealth to avoid JS detection"""
        if not PLAYWRIGHT_AVAILABLE:
            return None
            
        async with async_playwright() as p:
            # Use persistent context to appear more like real browser
            browser = await p.chromium.launch_persistent_context(
                user_data_dir=f"./browser_data_{random.randint(1000,9999)}",
                headless=False,  # Visible for debugging
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--disable-ipc-flooding-protection',
                    '--disable-renderer-backgrounding',
                    '--disable-background-timer-throttling',
                    '--disable-backgrounding-occluded-windows',
                    '--disable-field-trial-config',
                    '--disable-back-forward-cache',
                    '--disable-component-extensions-with-background-pages',
                    '--no-default-browser-check',
                    '--disable-default-apps',
                    '--disable-dev-shm-usage',
                    '--disable-extensions',
                    '--disable-plugins',
                    '--no-first-run',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-web-security',
                    '--allow-running-insecure-content',
                    '--disable-gpu',
                    '--hide-scrollbars',
                    '--disable-notifications',
                    '--disable-translate',
                    '--disable-logging',
                    '--mute-audio',
                    '--window-size=1200,800'
                ],
                viewport={'width': 1200, 'height': 800},
                user_agent=self.user_agent_rotator.get_random_agent(),
                ignore_https_errors=True,
                java_script_enabled=True,
                bypass_csp=True
            )
            
            page = await browser.new_page()
            
            # Enhanced stealth script
            await page.add_init_script("""
                // Override the permissions
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );

                // Override the `languages` property to use a custom getter
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });

                // Override the `plugins` property to use a custom getter
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });

                // Pass the Webdriver test
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });

                // Pass the Chrome test
                window.chrome = {
                    runtime: {},
                    // etc.
                };

                // Pass the Permissions test
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );

                // Pass the notifications test
                Object.defineProperty(window, 'Notification', {
                    value: function Notification(title, options) {
                        this.title = title;
                        this.options = options;
                    }
                });

                // Mock media devices
                Object.defineProperty(navigator, 'mediaDevices', {
                    value: {
                        enumerateDevices: () => Promise.resolve([])
                    },
                });
            """)
            
            try:
                if self.debug_mode:
                    print(f"🌐 Navigating to x.com/{username} with stealth...")
                
                # Set extra headers to appear more legitimate
                await page.set_extra_http_headers({
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Cache-Control': 'no-cache',
                    'DNT': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none',
                    'Upgrade-Insecure-Requests': '1',
                })
                
                # Add random delays to simulate human behavior
                await asyncio.sleep(random.uniform(1, 3))
                
                url = f"https://x.com/{username}"
                async response = await page.goto(url, wait_until='networkidle', timeout=45000)
                
                if self.debug_mode:
                    print(f"📄 Response status: {response.status if response else 'No response'}")
                    print(f"🔗 Final URL: {page.url}")
                
                # Check if we got redirected to a challenge page
                current_url = page.url
                if any(pattern in current_url for pattern in ['challenge', 'auth', 'login', 'block', 'verify']):
                    if self.debug_mode:
                        print("🚫 Redirected to challenge page - attempting to bypass...")
                    
                    # Try to go back and wait longer
                    await page.go_back()
                    await asyncio.sleep(10)
                    await page.goto(url, wait_until='networkidle', timeout=45000)
                
                # Wait for page to fully load with dynamic content
                await asyncio.sleep(8)
                
                # Take screenshot for debugging
                await page.screenshot(path=f"stealth_debug_{username}.png")
                if self.debug_mode:
                    print(f"📸 Screenshot saved: stealth_debug_{username}.png")
                
                # Get page content after all JS execution
                content = await page.content()
                
                # Save the actual rendered HTML
                with open(f"stealth_content_{username}.html", "w", encoding="utf-8") as f:
                    f.write(content)
                
                # Extract data using multiple methods
                user_data = await self._extract_with_advanced_methods(page, content, username)
                
                if self.debug_mode:
                    print(f"📊 Extracted data: {user_data}")
                
                if user_data:
                    return {
                        'content': content,
                        'username': username,
                        'method': 'playwright_stealth',
                        'success': True,
                        'user_data': user_data
                    }
                else:
                    return None
                
            except Exception as e:
                if self.debug_mode:
                    print(f"💥 Playwright stealth error: {e}")
                return None
            finally:
                await browser.close()
    
    async def _extract_with_advanced_methods(self, page, content, username):
        """Advanced data extraction methods"""
        user_data = {'username': username}
        
        if self.debug_mode:
            print("🕵️ Using advanced extraction methods...")
        
        # Method 1: Try to evaluate JavaScript in the page context
        try:
            # Execute JS to get follower counts from the DOM
            js_script = """
            () => {
                const data = {};
                
                // Look for follower counts in various elements
                const elements = document.querySelectorAll('a, span, div');
                for (const el of elements) {
                    const text = el.textContent || el.innerText;
                    if (text && text.match(/\\d+[KkMm]?\\s*(Followers|Following|Posts)/i)) {
                        if (text.includes('Followers')) data.followersText = text;
                        if (text.includes('Following')) data.followingText = text;
                        if (text.includes('Posts')) data.postsText = text;
                    }
                }
                
                // Look for specific data attributes
                const followerEl = document.querySelector('[data-testid*="follower"]');
                if (followerEl) data.followersEl = followerEl.textContent;
                
                const followingEl = document.querySelector('[data-testid*="following"]');
                if (followingEl) data.followingEl = followingEl.textContent;
                
                return data;
            }
            """
            
            js_result = await page.evaluate(js_script)
            if self.debug_mode:
                print(f"🔍 JS extraction result: {js_result}")
            
            # Parse the JS results
            if js_result:
                if js_result.get('followersText'):
                    user_data['followers_count'] = self._parse_number(js_result['followersText'])
                if js_result.get('followingText'):
                    user_data['following_count'] = self._parse_number(js_result['followingText'])
                if js_result.get('postsText'):
                    user_data['tweet_count'] = self._parse_number(js_result['postsText'])
                if js_result.get('followersEl'):
                    user_data['followers_count'] = self._parse_number(js_result['followersEl'])
                if js_result.get('followingEl'):
                    user_data['following_count'] = self._parse_number(js_result['followingEl'])
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ JS extraction failed: {e}")
        
        # Method 2: Use Playwright to click around and find data
        try:
            # Try to find and click on elements that might reveal data
            click_selectors = [
                'a[href*="followers"]',
                'a[href*="following"]',
                '[data-testid*="follower"]',
                '[data-testid*="following"]'
            ]
            
            for selector in click_selectors:
                try:
                    if await page.is_visible(selector):
                        await page.click(selector)
                        await asyncio.sleep(2)
                        
                        # Check if new data is revealed
                        new_content = await page.content()
                        new_data = self._extract_from_html_patterns(new_content)
                        if new_data:
                            user_data.update(new_data)
                            break
                            
                        await page.go_back()
                        await asyncio.sleep(1)
                except:
                    continue
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Interactive extraction failed: {e}")
        
        # Method 3: Fallback to HTML parsing
        if not any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
            html_data = self._extract_from_html_patterns(content)
            if html_data:
                user_data.update(html_data)
        
        # Set defaults
        for key in ['followers_count', 'following_count', 'tweet_count']:
            user_data.setdefault(key, 0)
        
        user_data.setdefault('has_description', False)
        user_data.setdefault('is_verified', False)
        user_data.setdefault('has_default_profile', False)
        user_data.setdefault('has_default_image', False)
        
        return user_data
    
    def _extract_from_html_patterns(self, html):
        """Extract data from HTML using patterns"""
        data = {}
        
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
                        count = self._parse_number(match.group(1))
                        if count > 0:
                            data[field] = count
                            break
                    except:
                        continue
        
        return data
    
    async def crawl_with_requests_stealth(self, username: str) -> Optional[Dict[str, Any]]:
        """Requests with advanced headers and session management"""
        try:
            if self.debug_mode:
                print("🔄 Trying requests with advanced stealth...")
            
            session = requests.Session()
            
            # Advanced headers to appear like a real browser
            session.headers.update({
                'User-Agent': self.user_agent_rotator.get_random_agent(),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Cache-Control': 'no-cache',
                'DNT': '1',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
            })
            
            # Add cookies to appear more legitimate
            session.cookies.update({
                'lang': 'en',
                'twid': f'u={random.randint(1000000000000000000, 9999999999999999999)}',
            })
            
            url = f"https://x.com/{username}"
            response = session.get(url, timeout=20)
            
            if self.debug_mode:
                print(f"📄 Requests status: {response.status_code}")
                print(f"🔗 Final URL: {response.url}")
            
            # Check if we got redirected
            if any(pattern in response.url for pattern in ['challenge', 'auth', 'login', 'block']):
                if self.debug_mode:
                    print("🚫 Requests got redirected to challenge page")
                return None
            
            if response.status_code == 200:
                user_data = self._extract_from_html_patterns(response.text)
                user_data['username'] = username
                
                if any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
                    return {
                        'content': response.text,
                        'username': username,
                        'method': 'requests_stealth',
                        'success': True,
                        'user_data': user_data
                    }
            
        except Exception as e:
            if self.debug_mode:
                print(f"💥 Requests stealth error: {e}")
        
        return None
    
    async def crawl_with_crawl4ai_stealth(self, username: str) -> Optional[Dict[str, Any]]:
        """Crawl4ai with stealth configuration"""
        if not CRAWL4AI_AVAILABLE:
            return None
            
        try:
            if self.debug_mode:
                print("🔄 Trying crawl4ai with stealth...")
            
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(
                    url=f"https://x.com/{username}",
                    word_count_threshold=1,
                    wait_for=8000,  # Longer wait for JS
                    css_selector="body",
                    chunking_strategy="simple",
                    use_cached_browser=True,
                    browser_config={
                        "stealth_mode": True,
                        "random_user_agent": True,
                    }
                )
                
                if result.success:
                    user_data = self._extract_from_html_patterns(result.html)
                    user_data['username'] = username
                    
                    if any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
                        return {
                            'content': result.html,
                            'username': username,
                            'method': 'crawl4ai_stealth',
                            'success': True,
                            'user_data': user_data
                        }
                        
        except Exception as e:
            if self.debug_mode:
                print(f"💥 Crawl4ai stealth error: {e}")
        
        return None
    
    def _parse_number(self, text):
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
    
    def _has_real_data(self, result):
        """Check if we have real data"""
        if result.get('user_data'):
            user_data = result['user_data']
            counts = [user_data.get('followers_count', 0), 
                     user_data.get('following_count', 0),
                     user_data.get('tweet_count', 0)]
            has_data = any(count > 0 for count in counts)
            
            if self.debug_mode:
                print(f"📊 Data validation: {has_data} (counts: {counts})")
            
            return has_data
        
        return False

class RateLimiter:
    def __init__(self):
        self.last_request = 0
        self.min_delay = 15  # Even longer delays for stealth
    
    async def wait(self):
        elapsed = time.time() - self.last_request
        if elapsed < self.min_delay:
            wait_time = self.min_delay - elapsed + random.uniform(5, 10)
            print(f"😴 Stealth rate limiting: waiting {wait_time:.1f}s")
            await asyncio.sleep(wait_time)
        self.last_request = time.time()

class UserAgentRotator:
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'
        ]
    
    def get_random_agent(self):
        return random.choice(self.user_agents)
