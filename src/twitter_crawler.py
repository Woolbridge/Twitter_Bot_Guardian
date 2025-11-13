import tweepy
import pandas as pd
import time
import json
import os
from datetime import datetime
from twitter_config import TwitterConfig

class TwitterCrawler:
    def __init__(self):
        self.config = TwitterConfig()
        self.client = self.config.get_client()
        self.api_v1 = self.config.get_api_v1()
        self.crawled_data = []
        
    def load_bot_dataset(self, filepath="data/raw/twitter_bots_accounts.csv"):
        """Charge le dataset Kaggle avec les IDs de comptes"""
        try:
            df = pd.read_csv(filepath)
            print(f"✅ Dataset chargé: {len(df)} comptes")
            return df
        except FileNotFoundError:
            print("❌ Dataset non trouvé. Téléchargez-le depuis Kaggle d'abord.")
            return None
    
    def crawl_account_info(self, user_ids, batch_size=100, max_accounts=1000):
        """Récupère les informations des comptes via l'API Twitter"""
        crawled_accounts = []
        
        for i in range(0, min(len(user_ids), max_accounts), batch_size):
            batch = user_ids[i:i + batch_size]
            print(f"📡 Crawling batch {i//batch_size + 1}...")
            
            try:
                # Récupérer les informations utilisateur
                users = self.client.get_users(
                    ids=batch,
                    user_fields=[
                        'created_at', 'description', 'location', 'public_metrics',
                        'verified', 'protected', 'url', 'profile_image_url'
                    ]
                )
                
                for user in users.data:
                    account_data = self._extract_account_features(user)
                    crawled_accounts.append(account_data)
                
                # Respecter les limites de rate limiting
                time.sleep(1)
                
            except tweepy.TooManyRequests:
                print("⏳ Rate limit atteint, attente de 15 minutes...")
                time.sleep(15 * 60)
            except Exception as e:
                print(f"❌ Erreur: {e}")
                continue
        
        return crawled_accounts
    
    def _extract_account_features(self, user):
        """Extrait les features d'un compte Twitter"""
        public_metrics = user.public_metrics
        
        return {
            'user_id': user.id,
            'username': user.username,
            'created_at': user.created_at,
            'description': user.description,
            'location': user.location,
            'verified': user.verified,
            'protected': user.protected,
            
            # Métriques principales
            'followers_count': public_metrics['followers_count'],
            'following_count': public_metrics['following_count'],
            'tweet_count': public_metrics['tweet_count'],
            'listed_count': public_metrics['listed_count'],
            
            # Features calculées
            'account_age_days': (datetime.now() - user.created_at).days if user.created_at else 0,
            'has_description': bool(user.description and user.description.strip()),
            'has_location': bool(user.location and user.location.strip()),
            'default_profile': self._is_default_profile(user),
            'default_profile_image': self._is_default_image(user.profile_image_url),
            
            # Label (sera ajouté plus tard)
            'is_bot': None
        }
    
    def _is_default_profile(self, user):
        """Détermine si le profile est par défaut"""
        # Logique pour détecter un profile par défaut
        default_names = ['Twitter', 'User']
        if user.username and any(name in user.username for name in default_names):
            return True
        if not user.description:
            return True
        return False
    
    def _is_default_image(self, profile_image_url):
        """Détermine si l'image de profile est par défaut"""
        default_patterns = ['default_profile', 'normal.png', 'default_profile_images']
        if any(pattern in profile_image_url for pattern in default_patterns):
            return True
        return False
    
    def save_crawled_data(self, accounts, filename=None):
        """Sauvegarde les données crawléees"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawled_accounts_{timestamp}.csv"
        
        filepath = os.path.join("data/raw/crawled_accounts", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        df = pd.DataFrame(accounts)
        df.to_csv(filepath, index=False)
        print(f"✅ Données sauvegardées: {filepath}")
        return filepath

# Utilisation
if __name__ == "__main__":
    crawler = TwitterCrawler()
    
    # Charger le dataset Kaggle
    bot_dataset = crawler.load_bot_dataset()
    
    if bot_dataset is not None:
        # Prendre les premiers 500 IDs de comptes bots
        bot_user_ids = bot_dataset['user_id'].head(500).tolist()
        
        # Crawler les informations
        crawled_bots = crawler.crawl_account_info(bot_user_ids, max_accounts=500)
        
        # Sauvegarder
        crawler.save_crawled_data(crawled_bots, "crawled_bots.csv")
        
        print(f"🎉 {len(crawled_bots)} comptes bots crawléees!")
