# src/precise_x_parser.py
import requests
import re
import json
from typing import Optional, Dict, Any
from bs4 import BeautifulSoup
from datetime import datetime

class PreciseXParser:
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
        })
    
    def crawl_profile(self, username: str) -> Optional[Dict[str, Any]]:
        """Crawl X profile using precise HTML targeting"""
        try:
            if self.debug_mode:
                print(f"🔍 Precise crawling @{username}")
            
            url = f"https://x.com/{username}"
            response = self.session.get(url, timeout=15)
            
            if response.status_code != 200:
                return None
            
            # Parse with precise targeting
            user_data = self.parse_precise_html(response.text, username)
            
            if self.debug_mode:
                print(f"📊 Precise data: {user_data}")
            
            if any(user_data.get(k, 0) > 0 for k in ['followers_count', 'following_count', 'tweet_count']):
                return {
                    'content': response.text,
                    'username': username,
                    'method': 'precise_parser',
                    'success': True,
                    'user_data': user_data
                }
            else:
                return None
                
        except Exception as e:
            if self.debug_mode:
                print(f"💥 Precise crawl failed: {e}")
            return None
    
    def parse_precise_html(self, html: str, username: str) -> Dict[str, Any]:
        """Parse X HTML using precise CSS selectors"""
        user_data = {
            'username': username,
            'followers_count': 0,
            'following_count': 0,
            'tweet_count': 0,
            'has_description': False,
            'has_location': False,
            'location': '',
            'joined_date': '',
            'account_age_days': 0,
            'is_verified': False,
            'has_default_profile': False,
            'has_default_image': False
        }
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # 1. EXTRACT LOCATION
        location_spans = soup.find_all('span', class_=lambda x: x and 'css-1jxf684' in x and 'r-bcqeeo' in x and 'r-1ttztb7' in x)
        for span in location_spans:
            text = span.get_text().strip()
            if text and not any(keyword in text.lower() for keyword in ['joined', 'followers', 'following', 'posts']):
                # This is likely the location
                user_data['location'] = text
                user_data['has_location'] = True
                if self.debug_mode:
                    print(f"📍 Location: {text}")
                break
        
        # 2. EXTRACT JOINED DATE
        for span in location_spans:
            text = span.get_text().strip()
            if 'joined' in text.lower():
                user_data['joined_date'] = text
                user_data['account_age_days'] = self.calculate_account_age(text)
                if self.debug_mode:
                    print(f"📅 Joined: {text} (Age: {user_data['account_age_days']} days)")
                break
        
        # 3. EXTRACT FOLLOWERS COUNT
        followers_link = soup.find('a', href=lambda x: x and 'followers' in x)
        if followers_link:
            # Look for the number span inside the followers link
            number_spans = followers_link.find_all('span', class_=lambda x: x and 'css-1jxf684' in x)
            for span in number_spans:
                text = span.get_text().strip()
                if text and any(char.isdigit() for char in text):
                    count = self.parse_number(text)
                    if count > 0:
                        user_data['followers_count'] = count
                        if self.debug_mode:
                            print(f"👥 Followers: {count}")
                        break
        
        # 4. EXTRACT FOLLOWING COUNT
        following_link = soup.find('a', href=lambda x: x and 'following' in x)
        if following_link:
            number_spans = following_link.find_all('span', class_=lambda x: x and 'css-1jxf684' in x)
            for span in number_spans:
                text = span.get_text().strip()
                if text and any(char.isdigit() for char in text):
                    count = self.parse_number(text)
                    if count > 0:
                        user_data['following_count'] = count
                        if self.debug_mode:
                            print(f"🤝 Following: {count}")
                        break
        
        # 5. EXTRACT POST COUNT (approximate from timeline)
        tweet_cells = soup.find_all('div', {'data-testid': 'cellInnerDiv'})
        user_data['tweet_count'] = len(tweet_cells) * 20  # Estimate based on visible tweets
        if self.debug_mode:
            print(f"📝 Estimated posts: {user_data['tweet_count']} (from {len(tweet_cells)} visible cells)")
        
        # 6. CHECK FOR VERIFICATION
        verified_indicators = [
            soup.find('svg', string=lambda x: x and 'Verified' in str(x) if x else False),
            soup.find('span', string=lambda x: x and 'Verified' in str(x) if x else False),
            soup.find('div', {'aria-label': lambda x: x and 'Verified' in str(x) if x else False})
        ]
        
        if any(verified_indicators):
            user_data['is_verified'] = True
            if self.debug_mode:
                print("✅ Account is verified")
        
        # 7. CHECK FOR DESCRIPTION/BIO
        # Look for bio in common locations
        bio_indicators = [
            soup.find('div', {'data-testid': 'UserDescription'}),
            soup.find('div', string=lambda x: x and len(str(x)) > 20 if x else False),  # Long text
        ]
        
        if any(bio_indicators):
            user_data['has_description'] = True
            if self.debug_mode:
                print("📝 Has description/bio")
        
        # 8. CHECK FOR DEFAULT PROFILE IMAGE
        profile_images = soup.find_all('img', src=lambda x: x and 'profile_images' in x if x else False)
        if profile_images:
            for img in profile_images:
                src = img.get('src', '')
                if 'default_profile' in src or 'egg' in src:
                    user_data['has_default_image'] = True
                    if self.debug_mode:
                        print("🥚 Has default profile image")
                    break
            else:
                user_data['has_default_image'] = False
        else:
            user_data['has_default_image'] = True  # No profile image found
        
        # 9. CHECK FOR DEFAULT PROFILE (heuristic)
        if (not user_data['has_description'] and 
            not user_data['has_location'] and 
            user_data['followers_count'] < 10):
            user_data['has_default_profile'] = True
            if self.debug_mode:
                print("⚙️ Default profile detected")
        
        return user_data
    
    def calculate_account_age(self, joined_text: str) -> int:
        """Calculate account age in days from joined date"""
        try:
            # Parse "Joined April 2009"
            match = re.search(r'Joined\s+(\w+)\s+(\d{4})', joined_text, re.IGNORECASE)
            if match:
                month_str = match.group(1)
                year_str = match.group(2)
                
                month_map = {
                    'january': 1, 'february': 2, 'march': 3, 'april': 4,
                    'may': 5, 'june': 6, 'july': 7, 'august': 8,
                    'september': 9, 'october': 10, 'november': 11, 'december': 12
                }
                
                month = month_map.get(month_str.lower(), 1)
                year = int(year_str)
                
                # Approximate join date as 15th of the month
                join_date = datetime(year, month, 15)
                today = datetime.now()
                
                age_days = (today - join_date).days
                return max(age_days, 1)
        except:
            pass
        
        # Default to 365 days if parsing fails
        return 365
    
    def parse_number(self, text: str) -> int:
        """Parse number from text (handles 159.3K, etc.)"""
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
            # Remove commas and parse
            clean_text = text.replace(',', '')
            try:
                return int(clean_text)
            except:
                return 0
