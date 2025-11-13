# src/x_direct_parser.py
import requests
import re
import json
from typing import Optional, Dict, Any
from bs4 import BeautifulSoup
import logging

class XDirectParser:
    def __init__(self, debug_mode=True):
        self.debug_mode = debug_mode
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with proper headers"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
        })
    
    def extract_user_data(self, username: str) -> Optional[Dict[str, Any]]:
        """Extract user data directly from X.com HTML"""
        try:
            if self.debug_mode:
                print(f"🔍 Extracting data for @{username}")
            
            url = f"https://x.com/{username}"
            response = self.session.get(url, timeout=15)
            
            if response.status_code != 200:
                if self.debug_mode:
                    print(f"❌ HTTP {response.status_code} for {username}")
                return None
            
            if self.debug_mode:
                print(f"✅ Got {len(response.text)} characters of HTML")
            
            # Save HTML for analysis
            with open(f"debug_{username}_raw.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            
            # Parse the HTML
            user_data = self._parse_x_html(response.text, username)
            
            if self.debug_mode:
                print(f"📊 Parsed data: {user_data}")
            
            return user_data
            
        except Exception as e:
            if self.debug_mode:
                print(f"💥 Extraction failed: {e}")
            return None
    
    def _parse_x_html(self, html: str, username: str) -> Dict[str, Any]:
        """Parse X.com HTML to extract user data"""
        user_data = {
            'username': username,
            'followers_count': 0,
            'following_count': 0,
            'tweet_count': 0,
            'has_description': False,
            'is_verified': False,
            'has_default_profile': False,
            'has_default_image': False
        }
        
        soup = BeautifulSoup(html, 'html.parser')
        
        if self.debug_mode:
            print("🔍 Analyzing HTML structure...")
        
        # Method 1: Look for data in meta tags
        self._extract_from_meta_tags(soup, user_data)
        
        # Method 2: Look for data in script tags (JSON-LD, etc.)
        self._extract_from_script_tags(soup, user_data)
        
        # Method 3: Look for data in visible text
        self._extract_from_visible_text(soup, user_data)
        
        # Method 4: Look for specific X.com patterns
        self._extract_x_specific_patterns(soup, user_data)
        
        # Method 5: Extract from data attributes
        self._extract_from_data_attributes(soup, user_data)
        
        if self.debug_mode:
            print(f"📋 Final extracted data: {user_data}")
        
        return user_data
    
    def _extract_from_meta_tags(self, soup: BeautifulSoup, user_data: Dict[str, Any]):
        """Extract data from meta tags"""
        try:
            # Look for Open Graph meta tags
            meta_tags = soup.find_all('meta')
            for meta in meta_tags:
                name = meta.get('name', '') or meta.get('property', '')
                content = meta.get('content', '')
                
                if 'follower' in name.lower() and content.isdigit():
                    user_data['followers_count'] = int(content)
                elif 'following' in name.lower() and content.isdigit():
                    user_data['following_count'] = int(content)
                elif 'tweet' in name.lower() and content.isdigit():
                    user_data['tweet_count'] = int(content)
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Meta tag extraction failed: {e}")
    
    def _extract_from_script_tags(self, soup: BeautifulSoup, user_data: Dict[str, Any]):
        """Extract data from script tags (JSON data)"""
        try:
            scripts = soup.find_all('script')
            
            for script in scripts:
                script_text = script.string
                if not script_text:
                    continue
                
                # Look for JSON-LD data
                if '@type' in script_text and 'Person' in script_text:
                    try:
                        # Try to parse as JSON-LD
                        json_data = json.loads(script_text)
                        if isinstance(json_data, dict) and json_data.get('@type') == 'Person':
                            user_data['followers_count'] = json_data.get('interactionStatistic', {}).get('userInteractionCount', 0)
                    except:
                        pass
                
                # Look for X-specific data patterns
                patterns = [
                    r'"followers_count":\s*(\d+)',
                    r'"following_count":\s*(\d+)',
                    r'"statuses_count":\s*(\d+)',
                    r'"friends_count":\s*(\d+)',
                    r'"verified":\s*(true|false)',
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, script_text, re.IGNORECASE)
                    for match in matches:
                        if 'followers_count' in pattern:
                            user_data['followers_count'] = max(user_data['followers_count'], int(match))
                        elif 'following_count' in pattern or 'friends_count' in pattern:
                            user_data['following_count'] = max(user_data['following_count'], int(match))
                        elif 'statuses_count' in pattern:
                            user_data['tweet_count'] = max(user_data['tweet_count'], int(match))
                        elif 'verified' in pattern:
                            user_data['is_verified'] = match.lower() == 'true'
                            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Script tag extraction failed: {e}")
    
    def _extract_from_visible_text(self, soup: BeautifulSoup, user_data: Dict[str, Any]):
        """Extract data from visible text content"""
        try:
            # Get all visible text
            visible_text = soup.get_text()
            
            # Save visible text for debugging
            with open(f"debug_{user_data['username']}_text.txt", "w", encoding="utf-8") as f:
                f.write(visible_text)
            
            if self.debug_mode:
                print(f"📝 Visible text sample: {visible_text[:500]}...")
            
            # Look for patterns in text
            patterns = {
                'followers_count': [
                    r'(\d[\d,]*)\s*Followers',
                    r'Followers[\s\S]*?(\d[\d,]*)',
                    r'(\d+)\s*people[\s\S]*?follow',
                ],
                'following_count': [
                    r'(\d[\d,]*)\s*Following',
                    r'Following[\s\S]*?(\d[\d,]*)',
                ],
                'tweet_count': [
                    r'(\d[\d,]*)\s*Posts',
                    r'Posts[\s\S]*?(\d[\d,]*)',
                ]
            }
            
            for field, pattern_list in patterns.items():
                for pattern in pattern_list:
                    matches = re.findall(pattern, visible_text, re.IGNORECASE | re.DOTALL)
                    for match in matches:
                        if match:
                            count = self._parse_number(match)
                            if count > user_data[field]:
                                user_data[field] = count
                                if self.debug_mode:
                                    print(f"✅ Found {field}: {count} (pattern: {pattern})")
            
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Visible text extraction failed: {e}")
    
    def _extract_x_specific_patterns(self, soup: BeautifulSoup, user_data: Dict[str, Any]):
        """Extract data using X.com specific patterns"""
        try:
            # Look for specific X.com CSS classes and data attributes
            selectors = [
                # Followers
                ('[data-testid*="follower"]', 'followers_count'),
                ('a[href*="followers"]', 'followers_count'),
                ('[href*="/followers"]', 'followers_count'),
                
                # Following
                ('[data-testid*="following"]', 'following_count'),
                ('a[href*="following"]', 'following_count'),
                ('[href*="/following"]', 'following_count'),
                
                # Posts
                ('[data-testid*="tweet"]', 'tweet_count'),
                ('a[href*="/with_replies"]', 'tweet_count'),
            ]
            
            for selector, field in selectors:
                elements = soup.select(selector)
                for element in elements:
                    text = element.get_text()
                    if text:
                        count = self._parse_number(text)
                        if count > user_data[field]:
                            user_data[field] = count
                            if self.debug_mode:
                                print(f"✅ Found {field}: {count} (selector: {selector})")
            
            # Check for verification badge
            verified_selectors = [
                '[data-testid="icon-verified"]',
                '[aria-label*="Verified"]',
                '.verified',
                '[aria-label="Verified account"]'
            ]
            
            for selector in verified_selectors:
                if soup.select(selector):
                    user_data['is_verified'] = True
                    if self.debug_mode:
                        print("✅ Account is verified")
                    break
            
            # Check for description/bio
            desc_selectors = [
                '[data-testid="UserDescription"]',
                '[data-testid="UserBio"]',
                '.profile-bio',
                '[dir="auto"]'  # Common for bio text
            ]
            
            for selector in desc_selectors:
                if soup.select(selector):
                    user_data['has_description'] = True
                    if self.debug_mode:
                        print("✅ Found description/bio")
                    break
                    
        except Exception as e:
            if self.debug_mode:
                print(f"❌ X-specific pattern extraction failed: {e}")
    
    def _extract_from_data_attributes(self, soup: BeautifulSoup, user_data: Dict[str, Any]):
        """Extract data from data attributes"""
        try:
            # Look for elements with data attributes containing counts
            elements_with_data = soup.find_all(attrs={"data-count": True})
            for element in elements_with_data:
                data_count = element.get('data-count')
                if data_count and data_count.isdigit():
                    count = int(data_count)
                    element_text = element.get_text()
                    
                    if 'follower' in element_text.lower():
                        user_data['followers_count'] = max(user_data['followers_count'], count)
                    elif 'following' in element_text.lower():
                        user_data['following_count'] = max(user_data['following_count'], count)
                    elif 'post' in element_text.lower() or 'tweet' in element_text.lower():
                        user_data['tweet_count'] = max(user_data['tweet_count'], count)
                        
        except Exception as e:
            if self.debug_mode:
                print(f"❌ Data attribute extraction failed: {e}")
    
    def _parse_number(self, text: str) -> int:
        """Parse number from text"""
        if not text:
            return 0
            
        text = str(text).strip()
        
        if self.debug_mode:
            print(f"🔢 Parsing number from: '{text}'")
        
        # Handle K, M suffixes
        if 'K' in text.upper():
            num = re.search(r'([\d.]+)', text)
            result = int(float(num.group(1)) * 1000) if num else 0
        elif 'M' in text.upper():
            num = re.search(r'([\d.]+)', text)
            result = int(float(num.group(1)) * 1000000) if num else 0
        else:
            # Remove commas and non-numeric characters except dots
            clean_text = re.sub(r'[^\d.]', '', text.replace(',', ''))
            try:
                if '.' in clean_text:
                    result = int(float(clean_text))
                else:
                    result = int(clean_text) if clean_text else 0
            except:
                result = 0
        
        if self.debug_mode:
            print(f"🔢 Parsed result: {result}")
        
        return result
