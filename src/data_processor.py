import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import re
from datetime import datetime

class DataProcessor:
    def __init__(self):
        pass
    
    def extract_features_from_html(self, html_content, username):
        """Extract features from HTML content and return numeric values only"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        features = {
            'username': username,
            'followers_count': self._extract_followers_count(soup),
            'following_count': self._extract_following_count(soup),
            'tweet_count': self._extract_tweet_count(soup),
            'listed_count': self._extract_listed_count(soup),
            'has_description': int(self._has_description(soup)),
            'has_location': int(self._has_location(soup)),
            'is_verified': int(self._is_verified(soup)),
            'has_default_profile': int(self._has_default_profile(soup)),
            'has_default_image': int(self._has_default_image(soup)),
        }
        
        # Calculate derived features
        derived_features = self._calculate_derived_features(features)
        features.update(derived_features)
        
        # Return only numeric features (remove username)
        return self._prepare_feature_vector(features)
    
    def convert_user_data_to_features(self, user_data):
        """Convert user_data dictionary to feature format"""
        features = {
            'followers_count': user_data.get('followers_count', 0),
            'following_count': user_data.get('following_count', 0),
            'tweet_count': user_data.get('tweet_count', 0),
            'listed_count': user_data.get('listed_count', 0),
            'has_description': int(user_data.get('has_description', False)),
            'has_location': int(user_data.get('has_location', False)),
            'is_verified': int(user_data.get('is_verified', False)),
            'has_default_profile': int(user_data.get('has_default_profile', False)),
            'has_default_image': int(user_data.get('has_default_image', False)),
        }
        
        # Use actual account age if available, otherwise estimate
        account_age_days = user_data.get('account_age_days', 0)
        if account_age_days == 0:
            # Estimate based on tweet count
            account_age_days = max(user_data.get('tweet_count', 0) / 5, 365)
        
        features['account_age_days'] = account_age_days
        
        # Calculate derived features
        followers = features['followers_count']
        following = features['following_count']
        tweets = features['tweet_count']
        
        features['followers_friends_ratio'] = followers / (following + 1)
        features['tweets_per_day'] = tweets / (account_age_days + 1)
        features['engagement_ratio'] = min(followers / (tweets + 1), 1.0)
        
        return self._prepare_feature_vector(features)
    
    def _extract_followers_count(self, soup):
        """Extract followers count with multiple fallbacks"""
        patterns = [
            r'([\d,]+)\s*Followers',
            r'followers["\']?\s*:\s*["\']?([\d,]+)',
        ]
        return self._extract_with_patterns(str(soup), patterns)
    
    def _extract_following_count(self, soup):
        """Extract following count"""
        patterns = [
            r'([\d,]+)\s*Following',
            r'following["\']?\s*:\s*["\']?([\d,]+)',
        ]
        return self._extract_with_patterns(str(soup), patterns)
    
    def _extract_tweet_count(self, soup):
        """Extract tweet count"""
        patterns = [
            r'([\d,]+)\s*Tweets',
            r'tweets["\']?\s*:\s*["\']?([\d,]+)',
        ]
        return self._extract_with_patterns(str(soup), patterns)
    
    def _extract_listed_count(self, soup):
        """Extract listed count (estimate)"""
        return 0  # Not always available
    
    def _has_description(self, soup):
        """Check if profile has description"""
        desc_patterns = [
            'profile-bio', 'description', 'bio'
        ]
        html_str = str(soup).lower()
        return any(pattern in html_str for pattern in desc_patterns)
    
    def _has_location(self, soup):
        """Check if profile has location"""
        location_patterns = [
            'location', 'profile-location'
        ]
        html_str = str(soup).lower()
        return any(pattern in html_str for pattern in location_patterns)
    
    def _is_verified(self, soup):
        """Check if profile is verified"""
        verified_patterns = [
            'verified', 'badge-verified'
        ]
        html_str = str(soup).lower()
        return any(pattern in html_str for pattern in verified_patterns)
    
    def _has_default_profile(self, soup):
        """Check if default profile (heuristic)"""
        # Multiple factors
        score = 0
        if not self._has_description(soup):
            score += 1
        if not self._has_location(soup):
            score += 1
        if self._extract_followers_count(soup) < 10:
            score += 1
            
        return score >= 2
    
    def _has_default_image(self, soup):
        """Check if default profile image"""
        default_patterns = [
            'default_profile', 'normal.png'
        ]
        html_str = str(soup).lower()
        return any(pattern in html_str for pattern in default_patterns)
    
    def _calculate_derived_features(self, features):
        """Calculate ratio-based features"""
        followers = features.get('followers_count', 1)
        following = features.get('following_count', 1)
        tweets = features.get('tweet_count', 0)
        
        # Estimate account age based on tweet count
        estimated_age = max(tweets / 5, 365)  # Simple heuristic
        
        return {
            'followers_friends_ratio': float(followers / (following + 1)),
            'tweets_per_day': float(tweets / (estimated_age + 1)),
            'engagement_ratio': float(min(followers / (tweets + 1), 1.0)),
            'account_age_days': float(estimated_age)
        }
    
    def _extract_with_patterns(self, html, patterns, default=0):
        """Extract number using multiple patterns"""
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1).replace(',', ''))
                except:
                    continue
        return default
    
    def _prepare_feature_vector(self, features):
        """Prepare feature vector for model prediction - ensure all values are numeric"""
        # Feature mapping to expected names
        feature_map = {
            'followers_count': 'followers_count',
            'following_count': 'following_count', 
            'tweet_count': 'tweet_count',
            'listed_count': 'listed_count',
            'account_age_days': 'account_age_days',
            'has_description': 'has_description',
            'has_location': 'has_location', 
            'followers_friends_ratio': 'followers_friends_ratio',
            'tweets_per_day': 'tweets_per_day',
            'engagement_ratio': 'engagement_ratio',
            'is_verified': 'is_verified',
            'has_default_profile': 'has_default_profile',
            'has_default_image': 'has_default_image'
        }
        
        # Create feature vector with only numeric values
        feature_vector = {}
        for key, mapped_key in feature_map.items():
            if key in features:
                # Ensure the value is numeric
                value = features[key]
                if isinstance(value, (int, float)):
                    feature_vector[mapped_key] = value
                else:
                    # Convert to numeric if possible
                    try:
                        feature_vector[mapped_key] = float(value)
                    except:
                        feature_vector[mapped_key] = 0.0
            else:
                feature_vector[mapped_key] = 0.0
        
        return feature_vector
    
    def create_training_features(self, df):
        """Create training features from dataframe (your existing method)"""
        # Your existing implementation
        return df
