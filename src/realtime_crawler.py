import pandas as pd
import numpy as np
import asyncio
import time
from datetime import datetime
from twikit_config import SyncTwikitClient
import joblib

class RealTimeCrawler:
    def __init__(self):
        self.twikit_client = SyncTwikitClient()
        self.model = None
        self.scaler = None
        self.feature_names = None
        
    def initialize(self):
        """Initialise Twikit et charge le modèle"""
        print("🔧 Initialisation du crawler temps réel...")
        
        # Initialiser Twikit
        twikit_ready = self.twikit_client.setup()
        
        # Charger le modèle
        try:
            self.model = joblib.load('models/best_model.joblib')
            scaler_data = joblib.load('models/scaler_with_features.joblib')
            self.scaler = scaler_data['scaler']
            self.feature_names = scaler_data['feature_names']
            print("✅ Modèle chargé")
        except Exception as e:
            print(f"❌ Erreur chargement modèle: {e}")
            return False
        
        return twikit_ready
    
    async def crawl_user_async(self, username):
        """Crawle un utilisateur en temps réel"""
        if not self.twikit_client.client:
            print("❌ Client Twikit non initialisé")
            return None
        
        try:
            print(f"📡 Crawling de @{username}...")
            user = await self.twikit_client.get_user_by_screen_name_async(username)
            
            if user:
                features = self._extract_features_from_user(user)
                return features
            else:
                print(f"❌ Utilisateur @{username} non trouvé")
                return None
                
        except Exception as e:
            print(f"❌ Erreur crawling @{username}: {e}")
            return None
    
    def crawl_user(self, username):
        """Version synchrone pour crawler un utilisateur"""
        try:
            return asyncio.run(self.crawl_user_async(username))
        except Exception as e:
            print(f"❌ Erreur crawling @{username}: {e}")
            return None
    
    def _extract_features_from_user(self, user):
        """Extrait les features d'un utilisateur Twikit"""
        try:
            created_at = user.created_at
            account_age_days = (datetime.now() - created_at).days if created_at else 0
            
            features = {
                'user_id': user.id,
                'username': user.screen_name,
                'created_at': created_at,
                'description': user.description,
                'location': user.location,
                'verified': user.verified,
                'protected': user.protected,
                
                # Métriques principales
                'followers_count': user.followers_count,
                'following_count': user.friends_count,
                'tweet_count': user.statuses_count,
                'listed_count': user.listed_count,
                
                # Features calculées
                'account_age_days': account_age_days,
                'has_description': bool(user.description and user.description.strip()),
                'has_location': bool(user.location and user.location.strip()),
                'default_profile': self._is_default_profile(user),
                'default_profile_image': self._is_default_image(user.profile_image_url),
                
                # Pour la prédiction
                'followers_friends_ratio': user.followers_count / (user.friends_count + 1),
                'tweets_per_day': user.statuses_count / (account_age_days + 1),
                'engagement_ratio': 0.1,  # À calculer avec les favoris si disponibles
                'is_verified': 1 if user.verified else 0,
                'has_default_profile': 1 if self._is_default_profile(user) else 0,
                'has_default_image': 1 if self._is_default_image(user.profile_image_url) else 0
            }
            
            print(f"✅ Features extraites pour @{user.screen_name}")
            return features
            
        except Exception as e:
            print(f"❌ Erreur extraction features: {e}")
            return None
    
    def _is_default_profile(self, user):
        """Détermine si le profile est par défaut"""
        if not user.description or len(user.description.strip()) < 10:
            return True
        default_bios = ['I love Twitter', 'This is my Twitter profile', 'Just setting up my Twitter']
        if user.description in default_bios:
            return True
        return False
    
    def _is_default_image(self, profile_image_url):
        """Détermine si l'image de profile est par défaut"""
        if not profile_image_url:
            return True
        default_patterns = ['default_profile', 'normal.png', 'default_profile_images']
        return any(pattern in profile_image_url for pattern in default_patterns)
    
    def predict_user(self, username):
        """Crawle un utilisateur et fait une prédiction"""
        features = self.crawl_user(username)
        
        if features is None:
            return None, None
        
        # Préparer les features pour la prédiction
        try:
            features_df = pd.DataFrame([features])
            features_ordered = features_df[self.feature_names]
            features_scaled = self.scaler.transform(features_ordered)
            
            # Prédiction
            prediction = self.model.predict(features_scaled)[0]
            probability = self.model.predict_proba(features_scaled)[0]
            
            return prediction, probability, features
            
        except Exception as e:
            print(f"❌ Erreur prédiction: {e}")
            return None, None, None
    
    def analyze_multiple_users(self, usernames):
        """Analyse plusieurs utilisateurs"""
        print(f"🔍 Analyse de {len(usernames)} utilisateurs...")
        
        results = []
        for username in usernames:
            print(f"\n--- Analyse de @{username} ---")
            prediction, probability, features = self.predict_user(username)
            
            if prediction is not None:
                result = {
                    'username': username,
                    'prediction': 'Bot' if prediction == 1 else 'Human',
                    'bot_probability': probability[1],
                    'human_probability': probability[0],
                    'confidence': max(probability),
                    'followers': features.get('followers_count', 0),
                    'following': features.get('following_count', 0),
                    'account_age_days': features.get('account_age_days', 0),
                    'tweets_per_day': features.get('tweets_per_day', 0)
                }
                results.append(result)
                
                status = "🚨 BOT" if prediction == 1 else "✅ HUMAN"
                print(f"Résultat: {status} ({probability[1]:.1%} bot)")
            
            # Pause pour éviter le rate limiting
            time.sleep(2)
        
        return results

def main():
    """Test du crawler temps réel"""
    print("🚀 TEST DU CRAWLER TEMPS RÉEL")
    print("=" * 50)
    
    crawler = RealTimeCrawler()
    
    if not crawler.initialize():
        print("❌ Initialisation échouée")
        return
    
    # Test avec quelques comptes connus
    test_usernames = [
        "elonmusk",      # Humain célèbre
        "twitter",       # Compte officiel
        "madeupbot1234", # Compte probablement inexistant
    ]
    
    print("🧪 Test de crawling en temps réel...")
    results = crawler.analyze_multiple_users(test_usernames)
    
    if results:
        print(f"\n📊 RÉSULTATS DU TEST:")
        for result in results:
            print(f"\n@{result['username']}:")
            print(f"  Prediction: {result['prediction']}")
            print(f"  Probabilité Bot: {result['bot_probability']:.1%}")
            print(f"  Confiance: {result['confidence']:.1%}")
            print(f"  Followers: {result['followers']}")
            print(f"  Compte âge: {result['account_age_days']} jours")
    else:
        print("❌ Aucun résultat obtenu")

if __name__ == "__main__":
    main()
