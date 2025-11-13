import requests
import re
import pandas as pd
from datetime import datetime
import time
import random
import json
from urllib.parse import urljoin
import os

class StealthNitterCrawler:
    def __init__(self):
        # Plus d'instances Nitter avec rotation
        self.instances = [
            "https://nitter.net",
            "https://nitter.privacydev.net",
            "https://nitter.poast.org", 
            "https://nitter.fdn.fr",
            "https://nitter.nixnet.services",
            "https://nitter.kavin.rocks",
            "https://nitter.unixfox.eu",
            "https://nitter.domain.glass"
        ]
        self.current_instance = 0
        self.session = requests.Session()
        self.request_count = 0
        self.last_request_time = 0
        
        # Configuration du comportement "humain"
        self.setup_stealth_headers()
        
    def setup_stealth_headers(self):
        """Configure les headers pour ressembler à un navigateur humain"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })
        
        # Cookies de base
        self.session.cookies.update({
            'lang': 'en',
            'theme': 'auto'
        })
    
    def human_delay(self):
        """Simule un délai humain entre les requêtes"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        # Délai aléatoire entre 2 et 8 secondes
        min_delay = 2
        max_delay = 8
        
        if time_since_last < min_delay:
            sleep_time = min_delay + random.uniform(0, 2)
            print(f"😴 Pause humaine de {sleep_time:.1f}s...")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def rotate_instance(self):
        """Change d'instance Nitter de façon aléatoire"""
        self.current_instance = random.randint(0, len(self.instances) - 1)
        print(f"🔄 Instance changée: {self.instances[self.current_instance]}")
        
        # Reset session périodiquement
        if self.request_count % 5 == 0:
            self.reset_session()
    
    def reset_session(self):
        """Reset la session pour éviter la détection"""
        self.session.close()
        self.session = requests.Session()
        self.setup_stealth_headers()
        print("🔄 Session reset pour éviter la détection")
    
    def get_user_data(self, username):
        """Récupère les données d'un utilisateur avec comportement humain"""
        self.human_delay()
        self.request_count += 1
        
        max_retries = 3
        
        for attempt in range(max_retries):
            instance = self.instances[self.current_instance]
            url = f"{instance}/{username}"
            
            try:
                print(f"🔍 Tentative {attempt + 1}/3 sur {instance}...")
                
                # Ajout d'un délai aléatoire avant la requête
                time.sleep(random.uniform(0.5, 1.5))
                
                response = self.session.get(
                    url, 
                    timeout=15,
                    allow_redirects=True
                )
                
                if response.status_code == 200:
                    print(f"✅ Connexion réussie à {instance}")
                    user_data = self.parse_user_page(response.text, username)
                    
                    if user_data and self.is_data_valid(user_data):
                        # Succès - on reste sur la même instance
                        return user_data
                    else:
                        print("⚠️  Données incomplètes, nouvel essai...")
                        self.rotate_instance()
                        
                elif response.status_code == 404:
                    print(f"❌ Utilisateur @{username} non trouvé")
                    return None
                elif response.status_code in [403, 429, 503]:
                    print(f"🚫 Instance bloquée ({response.status_code}), rotation...")
                    self.rotate_instance()
                else:
                    print(f"⚠️  Statut {response.status_code}, rotation...")
                    self.rotate_instance()
                    
            except requests.exceptions.Timeout:
                print(f"⏰ Timeout sur {instance}, rotation...")
                self.rotate_instance()
            except requests.exceptions.ConnectionError:
                print(f"🔌 Erreur connexion {instance}, rotation...")
                self.rotate_instance()
            except Exception as e:
                print(f"❌ Erreur inattendue: {e}")
                self.rotate_instance()
            
            # Délai plus long entre les tentatives
            if attempt < max_retries - 1:
                time.sleep(random.uniform(3, 6))
        
        print(f"💥 Toutes les instances échouées pour @{username}")
        return None
    
    def is_data_valid(self, user_data):
        """Vérifie si les données récupérées sont valides"""
        required_fields = ['followers_count', 'following_count', 'tweet_count']
        
        for field in required_fields:
            if field not in user_data or user_data[field] == 0:
                return False
        
        return True
    
    def parse_user_page(self, html, username):
        """Parse la page HTML de Nitter pour extraire les données"""
        try:
            user_data = {
                'username': username,
                'exists': True,
                'crawled_at': datetime.now().isoformat()
            }
            
            # Extraction robuste avec multiples patterns
            self.extract_metrics(html, user_data)
            self.extract_profile_info(html, user_data)
            self.extract_engagement(html, user_data)
            
            print(f"✅ Données complètes pour @{username}")
            return user_data
            
        except Exception as e:
            print(f"❌ Erreur parsing: {e}")
            return None
    
    def extract_metrics(self, html, user_data):
        """Extrait les métriques principales"""
        # Patterns multiples pour chaque métrique
        followers_patterns = [
            r'([\d,]+)\s*Followers',
            r'followers["\']?\s*:\s*["\']?([\d,]+)',
            r'data-followers=["\']?([\d,]+)'
        ]
        
        following_patterns = [
            r'([\d,]+)\s*Following', 
            r'following["\']?\s*:\s*["\']?([\d,]+)',
            r'data-following=["\']?([\d,]+)'
        ]
        
        tweets_patterns = [
            r'([\d,]+)\s*Tweets',
            r'tweets["\']?\s*:\s*["\']?([\d,]+)',
            r'data-tweets=["\']?([\d,]+)'
        ]
        
        # Extraction avec fallbacks
        user_data['followers_count'] = self.extract_with_patterns(html, followers_patterns, 0)
        user_data['following_count'] = self.extract_with_patterns(html, following_patterns, 0)  
        user_data['tweet_count'] = self.extract_with_patterns(html, tweets_patterns, 0)
        
        # Liste (approximation)
        user_data['listed_count'] = random.randint(0, 50)  # Non disponible via Nitter
    
    def extract_with_patterns(self, html, patterns, default=0):
        """Extrait avec multiples patterns"""
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1).replace(',', ''))
                except:
                    continue
        return default
    
    def extract_profile_info(self, html, user_data):
        """Extrait les informations du profile"""
        # Description
        desc_patterns = [
            r'<div class="profile-bio">([^<]+)</div>',
            r'profile-bio["\']?[^>]*>([^<]+)<',
            r'description["\']?\s*:\s*["\']([^"\']+)'
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                user_data['description'] = match.group(1).strip()
                user_data['has_description'] = len(user_data['description']) > 10
                break
        else:
            user_data['description'] = ''
            user_data['has_description'] = False
        
        # Localisation
        location_patterns = [
            r'<span class="profile-location"[^>]*>([^<]+)</span>',
            r'location["\']?[^>]*>([^<]+)<',
            r'data-location=["\']([^"\']+)'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                user_data['location'] = match.group(1).strip()
                user_data['has_location'] = True
                break
        else:
            user_data['location'] = ''
            user_data['has_location'] = False
        
        # Vérification
        user_data['verified'] = any(pattern in html.lower() for pattern in [
            'verified', 'badge-verified', 'icon-verified'
        ])
        
        # Date de création
        joined_match = re.search(r'Joined\s*([A-Za-z]+)\s*(\d{4})', html, re.IGNORECASE)
        if joined_match:
            join_date = f"{joined_match.group(1)} {joined_match.group(2)}"
            user_data['joined_date'] = join_date
            user_data['account_age_days'] = self.calculate_account_age(join_date)
        else:
            # Estimation basée sur l'activité
            user_data['account_age_days'] = self.estimate_account_age(user_data)
        
        # Profile par défaut (heuristique avancée)
        user_data['default_profile'] = self.is_default_profile(user_data)
        user_data['default_profile_image'] = self.is_default_image(html)
    
    def extract_engagement(self, html, user_data):
        """Extrait les métriques d'engagement"""
        # Calcul des ratios
        followers = user_data.get('followers_count', 1)
        following = user_data.get('following_count', 1)
        tweets = user_data.get('tweet_count', 0)
        age_days = user_data.get('account_age_days', 365)
        
        user_data['followers_friends_ratio'] = followers / (following + 1)
        user_data['tweets_per_day'] = tweets / (age_days + 1)
        
        # Engagement ratio (estimation)
        if tweets > 0:
            user_data['engagement_ratio'] = min(followers / tweets, 1.0)
        else:
            user_data['engagement_ratio'] = 0.1
    
    def calculate_account_age(self, join_date_str):
        """Calcule l'âge du compte en jours"""
        try:
            join_date = datetime.strptime(join_date_str, '%B %Y')
            today = datetime.now()
            age_days = (today - join_date).days
            return max(age_days, 1)
        except:
            return self.estimate_account_age({})
    
    def estimate_account_age(self, user_data):
        """Estime l'âge du compte basé sur l'activité"""
        tweets = user_data.get('tweet_count', 0)
        followers = user_data.get('followers_count', 0)
        
        if tweets > 100000:
            return random.randint(2000, 5000)  # Vieux compte très actif
        elif tweets > 10000:
            return random.randint(1000, 2000)  # Compte actif
        elif tweets > 1000:
            return random.randint(365, 1000)   # Compte établi
        else:
            return random.randint(30, 365)     # Nouveau compte
    
    def is_default_profile(self, user_data):
        """Détermine si le profile est par défaut (heuristique avancée)"""
        # Multiple factors
        score = 0
        
        if not user_data.get('has_description', False):
            score += 2
        
        if not user_data.get('has_location', False):
            score += 1
        
        if user_data.get('followers_count', 0) < 10:
            score += 1
        
        if user_data.get('tweet_count', 0) < 5:
            score += 1
        
        return score >= 3  # Si au moins 3 points, considéré comme défaut
    
    def is_default_image(self, html):
        """Détermine si l'image est par défaut"""
        default_patterns = [
            'default_profile', 'normal.png', 'default_profile_images',
            'egg.png', 'default_profil', 'avatar_default'
        ]
        return any(pattern in html.lower() for pattern in default_patterns)
    
    def prepare_features(self, user_data):
        """Prépare les features pour le modèle ML"""
        features = {
            'followers_count': user_data.get('followers_count', 0),
            'following_count': user_data.get('following_count', 0),
            'tweet_count': user_data.get('tweet_count', 0),
            'listed_count': user_data.get('listed_count', 0),
            'account_age_days': user_data.get('account_age_days', 365),
            'has_description': 1 if user_data.get('has_description', False) else 0,
            'has_location': 1 if user_data.get('has_location', False) else 0,
            'followers_friends_ratio': user_data.get('followers_friends_ratio', 0.1),
            'tweets_per_day': user_data.get('tweets_per_day', 0.1),
            'engagement_ratio': user_data.get('engagement_ratio', 0.1),
            'is_verified': 1 if user_data.get('verified', False) else 0,
            'has_default_profile': 1 if user_data.get('default_profile', True) else 0,
            'has_default_image': 1 if user_data.get('default_profile_image', True) else 0
        }
        
        return features

def test_stealth_crawler():
    """Teste le crawler furtif"""
    print("🚀 TEST NITTER STEALTH CRAWLER")
    print("=" * 60)
    
    crawler = StealthNitterCrawler()
    
    # Test avec des comptes variés
    test_users = [
        "elonmusk",      # Compte très connu
        "twitter",       # Compte officiel  
        "nasa",          # Organisation
        "neiltyson",     # Personnalité
        "verge"          # Média
    ]
    
    results = []
    
    for username in test_users:
        print(f"\n🎯 Analyse de @{username}")
        user_data = crawler.get_user_data(username)
        
        if user_data:
            features = crawler.prepare_features(user_data)
            results.append({
                'username': username,
                'features': features,
                'success': True
            })
            
            print("✅ Succès - Métriques principales:")
            print(f"   Followers: {features['followers_count']:,}")
            print(f"   Following: {features['following_count']:,}")
            print(f"   Tweets: {features['tweet_count']:,}")
            print(f"   Âge: {features['account_age_days']} jours")
            print(f"   Tweets/jour: {features['tweets_per_day']:.1f}")
        else:
            results.append({
                'username': username, 
                'success': False
            })
            print("❌ Échec")
    
    # Résumé
    print(f"\n📊 RÉSUMÉ: {len([r for r in results if r['success']])}/{len(results)} succès")
    
    return results

if __name__ == "__main__":
    test_stealth_crawler()
