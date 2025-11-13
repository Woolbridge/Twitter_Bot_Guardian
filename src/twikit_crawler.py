import pandas as pd
import numpy as np
import asyncio
import time
import os
from datetime import datetime
from twikit_config import SyncTwikitClient

class SmartTwikitCrawler:
    def __init__(self):
        self.client_wrapper = SyncTwikitClient()
        self.client = None
        self.crawled_data = []
        
    def initialize(self):
        """Initialise le client Twikit"""
        print("🔧 Initialisation de Twikit...")
        self.client = self.client_wrapper.setup()
        return self.client is not None
    
    def load_and_crawl_dataset(self, filepath="data/raw/twitter_bots_accounts.csv", max_accounts=200):
        """Charge le dataset et crawl les comptes avec leurs labels"""
        try:
            # Charger le dataset original
            original_df = pd.read_csv(filepath)
            print(f"✅ Dataset original chargé: {len(original_df)} comptes")
            
            # Identifier la colonne d'ID et de label
            id_column = self._find_id_column(original_df)
            label_column = self._find_label_column(original_df)
            
            print(f"🎯 Colonne ID: {id_column}, Colonne label: {label_column}")
            
            # Préparer les données pour le crawling
            accounts_to_crawl = original_df[[id_column, label_column]].head(max_accounts)
            
            # Crawler les comptes
            crawled_data = self.crawl_accounts_with_labels(accounts_to_crawl, id_column, label_column)
            
            return crawled_data, original_df
            
        except Exception as e:
            print(f"❌ Erreur de chargement: {e}")
            return None, None
    
    def _find_id_column(self, df):
        """Trouve la colonne contenant les IDs"""
        id_columns = ['user_id', 'id', 'twitter_id', 'userid', 'uid']
        for col in id_columns:
            if col in df.columns:
                return col
        return df.columns[0]  # Première colonne par défaut
    
    def _find_label_column(self, df):
        """Trouve la colonne contenant les labels bot/human"""
        label_columns = ['is_bot', 'bot', 'label', 'classification', 'type']
        for col in label_columns:
            if col in df.columns:
                return col
        # Si pas de label, on suppose que tout le dataset est des bots
        return None
    
    async def crawl_account_by_id_async(self, user_id):
        """Récupère les informations d'un compte par son ID"""
        try:
            user = await self.client.get_user_by_id(user_id)
            return self._extract_account_features(user)
        except Exception as e:
            print(f"❌ Erreur avec l'ID {user_id}: {e}")
            return None
    
    def crawl_accounts_with_labels(self, accounts_df, id_column, label_column, batch_size=10):
        """Crawl les comptes avec leurs labels originaux"""
        if not self.client:
            print("❌ Client Twikit non initialisé")
            return []
        
        crawled_accounts = []
        total = len(accounts_df)
        
        for i in range(0, total, batch_size):
            batch = accounts_df.iloc[i:i + batch_size]
            print(f"📡 Crawling batch {i//batch_size + 1}/{total//batch_size + 1}...")
            
            # Crawler le batch
            batch_results = asyncio.run(self._crawl_batch_with_labels_async(batch, id_column, label_column))
            
            # Ajouter les résultats réussis
            successful_crawls = [result for result in batch_results if result is not None]
            crawled_accounts.extend(successful_crawls)
            
            print(f"✅ Batch {i//batch_size + 1} terminé: {len(successful_crawls)}/{len(batch)} réussis")
            
            # Pause entre les batches
            if i + batch_size < total:
                print("⏳ Attente de 5 secondes...")
                time.sleep(5)
        
        return crawled_accounts
    
    async def _crawl_batch_with_labels_async(self, batch_df, id_column, label_column):
        """Crawl un batch de comptes avec leurs labels"""
        tasks = []
        for _, row in batch_df.iterrows():
            user_id = row[id_column]
            label = row[label_column] if label_column else 1  # 1 = bot par défaut
            task = self._crawl_single_account_with_label(user_id, label)
            tasks.append(task)
        
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _crawl_single_account_with_label(self, user_id, original_label):
        """Crawl un compte unique avec son label original"""
        try:
            account_data = await self.crawl_account_by_id_async(user_id)
            if account_data:
                # Ajouter le label original du dataset
                account_data['original_is_bot'] = original_label
                account_data['user_id_original'] = user_id
                return account_data
            return None
        except Exception as e:
            print(f"❌ Erreur avec l'ID {user_id}: {e}")
            return None
    
    def _extract_account_features(self, user):
        """Extrait les features actuelles d'un compte Twitter"""
        try:
            created_at = user.created_at
            account_age_days = (datetime.now() - created_at).days if created_at else 0
            
            return {
                'user_id': user.id,
                'username': user.screen_name,
                'created_at': created_at,
                'description': user.description,
                'location': user.location,
                'verified': user.verified,
                'protected': user.protected,
                
                # Métriques actuelles (scrapées maintenant)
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
                
                # Les labels seront ajoutés après le crawling
                'is_bot': None,  # Sera rempli avec original_is_bot
                'original_is_bot': None,  # Label du dataset original
                'user_id_original': None  # ID original du dataset
            }
        except Exception as e:
            print(f"❌ Erreur d'extraction: {e}")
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
        default_patterns = ['default_profile', 'normal.png', 'default_profile_images', 'default_profile_']
        return any(pattern in profile_image_url for pattern in default_patterns)
    
    def save_crawled_data(self, accounts, filename=None):
        """Sauvegarde les données crawléees avec labels"""
        if not accounts:
            print("❌ Aucune donnée à sauvegarder")
            return
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawled_with_labels_{timestamp}.csv"
        
        filepath = os.path.join("data/raw/crawled_accounts", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        df = pd.DataFrame(accounts)
        
        # S'assurer que le label final est cohérent
        if 'original_is_bot' in df.columns:
            df['is_bot'] = df['original_is_bot']
        
        df.to_csv(filepath, index=False)
        print(f"✅ Données sauvegardées: {filepath} ({len(accounts)} comptes)")
        return filepath

# Version de secours si Twikit n'est pas configuré
class FallbackCrawler:
    def create_realistic_training_data(self, original_csv_path, num_samples=500):
        """Crée des données réalistes basées sur le dataset original"""
        print("🔄 Création de données réalistes basées sur le dataset original...")
        
        # Charger le dataset original pour comprendre la distribution
        original_df = pd.read_csv(original_csv_path)
        
        # Analyser la distribution des bots/humains
        label_column = self._find_label_column(original_df)
        if label_column and label_column in original_df.columns:
            bot_ratio = original_df[label_column].mean()
            print(f"📊 Ratio de bots dans le dataset original: {bot_ratio:.2%}")
        else:
            bot_ratio = 0.7  # Par défaut, 70% de bots
            print("ℹ️  Pas de colonne de label trouvée, utilisation de 70% de bots par défaut")
        
        n_bots = int(num_samples * bot_ratio)
        n_humans = num_samples - n_bots
        
        print(f"🎯 Génération de {n_bots} bots et {n_humans} humains...")
        
        # Générer des données réalistes
        bots = self._generate_bot_accounts(n_bots)
        humans = self._generate_human_accounts(n_humans)
        
        all_accounts = bots + humans
        return all_accounts
    
    def _find_label_column(self, df):
        """Trouve la colonne contenant les labels bot/human"""
        label_columns = ['is_bot', 'bot', 'label', 'classification', 'type']
        for col in label_columns:
            if col in df.columns:
                return col
        # Si pas de label, on suppose que tout le dataset est des bots
        return None

    def _generate_bot_accounts(self, n_samples):
        """Génère des comptes bots réalistes"""
        accounts = []
        for i in range(n_samples):
            account = {
                'user_id': f"bot_{i}_{pd.Timestamp.now().value}",
                'username': f"bot_account_{i}",
                'followers_count': max(1, int(np.random.exponential(500))),
                'following_count': max(100, int(np.random.exponential(2000))),
                'tweet_count': max(1000, int(np.random.exponential(50000))),
                'listed_count': np.random.randint(0, 10),
                'account_age_days': np.random.randint(1, 200),
                'verified': np.random.random() < 0.02,
                'has_description': np.random.random() < 0.3,
                'has_location': np.random.random() < 0.2,
                'default_profile': np.random.random() < 0.8,
                'default_profile_image': np.random.random() < 0.7,
                'is_bot': 1,
                'original_is_bot': 1,
                'data_source': 'simulated_bot'
            }
            accounts.append(account)
        return accounts
    
    def _generate_human_accounts(self, n_samples):
        """Génère des comptes humains réalistes"""
        accounts = []
        for i in range(n_samples):
            account = {
                'user_id': f"human_{i}_{pd.Timestamp.now().value}",
                'username': f"human_user_{i}",
                'followers_count': max(10, int(np.random.exponential(1000))),
                'following_count': max(10, int(np.random.exponential(500))),
                'tweet_count': max(10, int(np.random.exponential(5000))),
                'listed_count': np.random.randint(1, 50),
                'account_age_days': np.random.randint(365, 3000),
                'verified': np.random.random() < 0.15,
                'has_description': np.random.random() < 0.9,
                'has_location': np.random.random() < 0.8,
                'default_profile': np.random.random() < 0.1,
                'default_profile_image': np.random.random() < 0.05,
                'is_bot': 0,
                'original_is_bot': 0,
                'data_source': 'simulated_human'
            }
            accounts.append(account)
        return accounts
