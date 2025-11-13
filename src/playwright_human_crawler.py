# src/playwright_human_crawler.py
import asyncio
import random
import time
from typing import Optional, Dict, Any
import re
import logging

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

class PlaywrightHumanCrawler:
    def __init__(self, debug_mode=True):
        self.debug_mode = debug_mode
        self.logger = logging.getLogger(__name__)
        
    async def crawl_profile(self, username: str) -> Optional[Dict[str, Any]]:
        """Crawl X profile using enhanced human-like browser behavior"""
        if not PLAYWRIGHT_AVAILABLE:
            if self.debug_mode:
                print("❌ Playwright not available")
            return None
            
        async with async_playwright() as p:
            browser = None
            try:
                # Launch Firefox with safe settings
                browser = await p.firefox.launch(
                    headless=False,  # VISIBLE MODE
                    args=[
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-background-timer-throttling',
                        '--disable-renderer-backgrounding',
                        '--no-default-browser-check',
                        '--no-first-run',
                        '--mute-audio',
                    ]
                )
                
                # Create context with viewport size
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
                    locale='en-US',
                    timezone_id='America/New_York',
                    permissions=[],
                    java_script_enabled=True,
                    ignore_https_errors=True,
                    extra_http_headers={
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                        'Accept-Language': 'en-US,en;q=0.5',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'DNT': '1',
                        'Connection': 'keep-alive',
                        'Upgrade-Insecure-Requests': '1',
                        'Sec-Fetch-Dest': 'document',
                        'Sec-Fetch-Mode': 'navigate',
                        'Sec-Fetch-Site': 'none',
                        'Cache-Control': 'max-age=0',
                    }
                )
                
                # Simplified stealth script
                await context.add_init_script("""
                    // Override the permissions
                    const originalQuery = window.navigator.permissions.query;
                    window.navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ?
                            Promise.resolve({ state: Notification.permission }) :
                            originalQuery(parameters)
                    );

                    // Override the `languages` property
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['en-US', 'en'],
                    });

                    // Override the `plugins` property
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5],
                    });

                    // Pass the Webdriver test
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });

                    // Mock media devices
                    Object.defineProperty(navigator, 'mediaDevices', {
                        value: {
                            enumerateDevices: () => Promise.resolve([])
                        },
                    });
                """)
                
                page = await context.new_page()
                
                if self.debug_mode:
                    print(f"🌐 Opening Firefox for @{username}")
                
                # Set reasonable timeouts
                page.set_default_timeout(60000)
                page.set_default_navigation_timeout(60000)
                
                # Navigate to profile
                url = f"https://x.com/{username}"
                
                try:
                    # Navigate with networkidle for better loading
                    response = await page.goto(url, wait_until='domcontentloaded', timeout=70000)
                    
                    if response and response.status >= 400:
                        if self.debug_mode:
                            print(f"❌ HTTP Error: {response.status}")
                        return None
                    
                    # Wait for page to stabilize
                    await page.wait_for_timeout(10000)
                    
                    # Check if we got blocked
                    page_content = await page.content()
                    if self.is_blocked_page(page_content):
                        if self.debug_mode:
                            print("🚫 Page is blocked")
                        return None
                    
                    # Perform human-like behavior
                    await self.perform_enhanced_human_behavior(page)
                    
                    # Wait a bit more for dynamic content
                    await page.wait_for_timeout(2000)
                    
                    # Extract data using enhanced parsing
                    user_data = await self.extract_profile_data(page, page_content, username)
                    
                    # Take screenshot for debugging
                    try:
                        await page.screenshot(path=f"debug_{username}.png")
                        if self.debug_mode:
                            print(f"📸 Screenshot saved: debug_{username}.png")
                    except Exception as e:
                        if self.debug_mode:
                            print(f"❌ Screenshot failed: {e}")
                    
                    if self.debug_mode:
                        print(f"📊 Extracted data: {user_data}")
                    
                    if user_data and any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
                        return {
                            'content': page_content,
                            'username': username,
                            'method': 'playwright_human_enhanced',
                            'success': True,
                            'user_data': user_data
                        }
                    else:
                        return None
                        
                except Exception as e:
                    if self.debug_mode:
                        print(f"❌ Navigation failed: {e}")
                    return None
                
            except Exception as e:
                if self.debug_mode:
                    print(f"💥 Browser launch failed: {e}")
                return None
            finally:
                if browser:
                    try:
                        if self.debug_mode:
                            print("🖥️ Closing browser...")
                        await browser.close()
                    except Exception as e:
                        if self.debug_mode:
                            print(f"❌ Browser close failed: {e}")
    
    async def perform_enhanced_human_behavior(self, page):
        """Perform enhanced human-like interactions"""
        if self.debug_mode:
            print("🎭 Performing enhanced human behavior...")
        
        try:
            # Random mouse movements
            viewport = page.viewport_size
            if viewport:
                for i in range(random.randint(2, 4)):
                    x = random.randint(50, viewport['width'] - 50)
                    y = random.randint(50, viewport['height'] - 50)
                    await page.mouse.move(x, y)
                    await page.wait_for_timeout(random.uniform(300, 1000))
            
            # Random scrolling
            scroll_patterns = [
                (300, 800),  # Small scrolls
                (500, 1200), # Medium scrolls
            ]
            
            for min_scroll, max_scroll in scroll_patterns:
                scroll_times = random.randint(1, 3)
                for i in range(scroll_times):
                    scroll_amount = random.randint(min_scroll, max_scroll)
                    direction = 1 if random.random() > 0.2 else -1
                    await page.mouse.wheel(0, scroll_amount * direction)
                    await page.wait_for_timeout(random.uniform(800, 2000))
            
            # Random reading pauses
            for i in range(random.randint(1, 3)):
                pause_time = random.uniform(1500, 3000)
                await page.wait_for_timeout(pause_time)
                
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Human behavior failed: {e}")
    
    async def extract_profile_data(self, page, page_content, username):
        """Extract comprehensive profile data from X profile"""
        user_data = {
            'username': username,
            'display_name': '',
            'followers_count': 0,
            'following_count': 0,
            'tweet_count': 0,
            'description': '',
            'location': '',
            'website': '',
            'join_date': '',
            'is_verified': False,
            'has_default_profile': False,
            'has_default_image': False,
            'account_age_days': 365,
            'tweets': []
        }
        
        try:
            # Extract using DOM parsing for better accuracy
            profile_info = await page.evaluate("""
                () => {
                    const data = {};
                    
                    // Extract display name
                    const displayNameSelectors = [
                        '[data-testid="UserName"] span',
                        '[data-testid="UserDescription"]',
                        'h1[role="heading"]',
                        '.profile-name',
                        '[dir="auto"] span'
                    ];
                    
                    for (const selector of displayNameSelectors) {
                        const element = document.querySelector(selector);
                        if (element && element.textContent && element.textContent.trim() && 
                            !element.textContent.includes('@') && 
                            element.textContent.length > 1) {
                            data.display_name = element.textContent.trim();
                            break;
                        }
                    }
                    
                    // Extract description/bio
                    const bioSelectors = [
                        '[data-testid="UserDescription"]',
                        '[data-testid="UserBio"]',
                        '[data-testid="profileHeaderBio"]',
                        '.profile-bio',
                        '[dir="auto"] div'
                    ];
                    
                    for (const selector of bioSelectors) {
                        const element = document.querySelector(selector);
                        if (element && element.textContent && element.textContent.trim().length > 5) {
                            data.description = element.textContent.trim();
                            break;
                        }
                    }
                    
                    // Extract location
                    const locationSelectors = [
                        '[data-testid="UserLocation"]',
                        '[data-testid="UserProfileHeader_Items"] span',
                        '.profile-location'
                    ];
                    
                    for (const selector of locationSelectors) {
                        const element = document.querySelector(selector);
                        if (element && element.textContent && element.textContent.trim()) {
                            const text = element.textContent.trim();
                            if (!text.includes('Joined') && !text.includes('http')) {
                                data.location = text;
                                break;
                            }
                        }
                    }
                    
                    // Extract website
                    const websiteSelectors = [
                        '[data-testid="UserUrl"]',
                        '[data-testid="UserProfileHeader_Items"] a',
                        '.profile-website'
                    ];
                    
                    for (const selector of websiteSelectors) {
                        const element = document.querySelector(selector);
                        if (element && element.href && element.textContent) {
                            data.website = element.textContent.trim();
                            break;
                        }
                    }
                    
                    // Extract join date
                    const joinDateSelectors = [
                        '[data-testid="UserJoinDate"]',
                        '[data-testid="UserProfileHeader_Items"] span'
                    ];
                    
                    for (const selector of joinDateSelectors) {
                        const element = document.querySelector(selector);
                        if (element && element.textContent && element.textContent.includes('Joined')) {
                            data.join_date = element.textContent.trim();
                            break;
                        }
                    }
                    
                    // Extract counts from links
                    const links = Array.from(document.querySelectorAll('a'));
                    links.forEach(link => {
                        const href = link.getAttribute('href');
                        const text = link.textContent;
                        
                        if (href && text) {
                            // Followers
                            if (href.includes('followers') && !href.includes('following')) {
                                const match = text.match(/([\\d.,]+[KkMm]?)/);
                                if (match) {
                                    data.followers_count = match[1];
                                }
                            }
                            // Following
                            else if (href.includes('following')) {
                                const match = text.match(/([\\d.,]+[KkMm]?)/);
                                if (match) {
                                    data.following_count = match[1];
                                }
                            }
                        }
                    });
                    
                    // Extract tweet count from profile header
                    const profileText = document.body.textContent;
                    const tweetMatch = profileText.match(/([\\d.,]+[KkMm]?)\\s*[Pp]osts/);
                    if (tweetMatch) {
                        data.tweet_count = tweetMatch[1];
                    }
                    
                    // Check verification
                    data.is_verified = !!document.querySelector('[aria-label*="Verified" i], [data-testid*="verified" i], path[d*="M22.5 12.5"]');
                    
                    return data;
                }
            """)
            
            # Update user_data with extracted info
            if profile_info:
                user_data.update({
                    'display_name': profile_info.get('display_name', ''),
                    'description': profile_info.get('description', ''),
                    'location': profile_info.get('location', ''),
                    'website': profile_info.get('website', ''),
                    'join_date': profile_info.get('join_date', ''),
                    'followers_count': self.parse_number(profile_info.get('followers_count', '0')),
                    'following_count': self.parse_number(profile_info.get('following_count', '0')),
                    'tweet_count': self.parse_number(profile_info.get('tweet_count', '0')),
                    'is_verified': profile_info.get('is_verified', False)
                })
            
            # Extract recent tweets
            user_data['tweets'] = await self.extract_tweets(page)
            
            # Fallback to visible text extraction if counts are 0
            if user_data['followers_count'] == 0 or user_data['following_count'] == 0 or user_data['tweet_count'] == 0:
                fallback_data = await self.extract_visible_data_fallback(page)
                if fallback_data:
                    if user_data['followers_count'] == 0:
                        user_data['followers_count'] = fallback_data.get('followers_count', 0)
                    if user_data['following_count'] == 0:
                        user_data['following_count'] = fallback_data.get('following_count', 0)
                    if user_data['tweet_count'] == 0:
                        user_data['tweet_count'] = fallback_data.get('tweet_count', 0)
            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Profile data extraction failed: {e}")
        
        return user_data
    
    async def extract_tweets(self, page):
        """Extract recent tweets from the profile"""
        tweets = []
        
        try:
            tweets_data = await page.evaluate("""
                () => {
                    const tweets = [];
                    const articleSelectors = [
                        'article[data-testid="tweet"]',
                        '[data-testid="tweet"]',
                        'div[role="article"]'
                    ];
                    
                    for (const selector of articleSelectors) {
                        const articles = document.querySelectorAll(selector);
                        articles.forEach(article => {
                            const tweetData = {};
                            
                            // Extract tweet text
                            const textElem = article.querySelector('[data-testid="tweetText"]');
                            if (textElem) {
                                tweetData.text = textElem.textContent.trim();
                            }
                            
                            // Extract tweet date
                            const timeLink = article.querySelector('a[href*="/status/"] time');
                            if (timeLink) {
                                tweetData.date = timeLink.getAttribute('datetime') || timeLink.textContent.trim();
                            }
                            
                            // Extract engagement metrics
                            const replyBtn = article.querySelector('[data-testid="reply"]');
                            const retweetBtn = article.querySelector('[data-testid="retweet"]');
                            const likeBtn = article.querySelector('[data-testid="like"]');
                            
                            if (replyBtn) {
                                const replyText = replyBtn.textContent;
                                const replyMatch = replyText.match(/(\\d+)/);
                                tweetData.replies = replyMatch ? parseInt(replyMatch[1]) : 0;
                            }
                            
                            if (retweetBtn) {
                                const retweetText = retweetBtn.textContent;
                                const retweetMatch = retweetText.match(/(\\d+)/);
                                tweetData.retweets = retweetMatch ? parseInt(retweetMatch[1]) : 0;
                            }
                            
                            if (likeBtn) {
                                const likeText = likeBtn.textContent;
                                const likeMatch = likeText.match(/(\\d+)/);
                                tweetData.likes = likeMatch ? parseInt(likeMatch[1]) : 0;
                            }
                            
                            if (tweetData.text) {
                                tweets.push(tweetData);
                            }
                        });
                        
                        if (tweets.length > 0) break;
                    }
                    
                    return tweets.slice(0, 10); // Return max 10 tweets
                }
            """)
            
            tweets = tweets_data or []
            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Tweet extraction failed: {e}")
        
        return tweets
    
    async def extract_visible_data_fallback(self, page):
        """Fallback method using visible text patterns"""
        user_data = {
            'followers_count': 0,
            'following_count': 0,
            'tweet_count': 0
        }
        
        try:
            visible_text = await page.evaluate("""
                () => {
                    return document.body.textContent;
                }
            """)
            
            patterns = {
                'followers_count': [
                    r'([\d.,]+[KkMm]?)\s*[Ff]ollowers',
                    r'[Ff]ollowers\s*([\d.,]+[KkMm]?)',
                    r'(\d+)\s*[Ff]ollowers',
                ],
                'following_count': [
                    r'([\d.,]+[KkMm]?)\s*[Ff]ollowing',
                    r'[Ff]ollowing\s*([\d.,]+[KkMm]?)',
                    r'(\d+)\s*[Ff]ollowing',
                ],
                'tweet_count': [
                    r'([\d.,]+[KkMm]?)\s*[Pp]osts',
                    r'[Pp]osts\s*([\d.,]+[KkMm]?)',
                    r'([\d.,]+[KkMm]?)\s*[Tt]weets',
                    r'[Tt]weets\s*([\d.,]+[KkMm]?)',
                    r'(\d+)\s*[Pp]osts',
                ]
            }
            
            for field, pattern_list in patterns.items():
                for pattern in pattern_list:
                    matches = re.findall(pattern, visible_text, re.IGNORECASE)
                    for match in matches:
                        count = self.parse_number(str(match))
                        if count > user_data[field]:
                            user_data[field] = count
            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Fallback extraction failed: {e}")
        
        return user_data
    
    def is_blocked_page(self, html: str) -> bool:
        """Check if we got a blocked/error page"""
        blocked_indicators = [
            #'Something went wrong',
            #'Try again',
            #'Rate limit exceeded',
            #'suspended',
            #'does not exist',
            #'This page is down',
            #'content is not available',
            #'restricted'
        ]
        return any(indicator.lower() in html.lower() for indicator in blocked_indicators)
    
    def parse_number(self, text: str) -> int:
        """Parse number from text with enhanced handling"""
        if not text:
            return 0
            
        text = str(text).strip()
        
        # Handle K, M suffixes
        if 'k' in text.lower():
            num = re.search(r'([\d.]+)', text)
            return int(float(num.group(1)) * 1000) if num else 0
        elif 'm' in text.lower():
            num = re.search(r'([\d.]+)', text)
            return int(float(num.group(1)) * 1000000) if num else 0
        else:
            # Remove all non-numeric characters except dots and commas
            clean_text = re.sub(r'[^\d.,]', '', text)
            # Remove commas and parse
            clean_text = clean_text.replace(',', '')
            try:
                if '.' in clean_text:
                    return int(float(clean_text))
                else:
                    return int(clean_text) if clean_text else 0
            except:
                return 0
