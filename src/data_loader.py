import pandas as pd
import numpy as np
import os

class DataLoader:
    def __init__(self):
        self.data_path = "data/raw/"
        
    def load_sample_data(self):
        """Charge des données d'exemple plus réalistes"""
        np.random.seed(42)
        
        # Créer un dataset plus grand et équilibré
        n_samples = 100  # 100 échantillons au lieu de 5
        
        data = {
            'followers_count': np.random.randint(10, 1000000, n_samples),
            'friends_count': np.random.randint(10, 10000, n_samples),
            'statuses_count': np.random.randint(100, 500000, n_samples),
            'favourites_count': np.random.randint(0, 50000, n_samples),
            'listed_count': np.random.randint(0, 500, n_samples),
            'default_profile': np.random.choice([True, False], n_samples, p=[0.7, 0.3]),
            'default_profile_image': np.random.choice([True, False], n_samples, p=[0.6, 0.4]),
            'verified': np.random.choice([True, False], n_samples, p=[0.1, 0.9]),
            'account_age_days': np.random.randint(1, 5000, n_samples),
            'is_bot': np.random.choice([0, 1], n_samples, p=[0.5, 0.5])  # 50/50 équilibré
        }
        
        return pd.DataFrame(data)
    
    def create_features(self, df):
        """Crée les features pour le modèle"""
        df = df.copy()
        
        # Features de ratio
        df['followers_friends_ratio'] = df['followers_count'] / (df['friends_count'] + 1)
        df['tweets_per_day'] = df['statuses_count'] / (df['account_age_days'] + 1)
        df['engagement_ratio'] = df['favourites_count'] / (df['statuses_count'] + 1)
        
        # Features booléennes
        df['has_default_profile'] = df['default_profile'].astype(int)
        df['has_default_image'] = df['default_profile_image'].astype(int)
        df['is_verified'] = df['verified'].astype(int)
        
        # Nettoyage des valeurs infinies
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.fillna(0)
        
        return df

# Utilisation
if __name__ == "__main__":
    loader = DataLoader()
    data = loader.load_sample_data()
    data_with_features = loader.create_features(data)
    print("Données chargées avec succès!")
    print(f"Shape: {data_with_features.shape}")
    print(f"Distribution des bots: {data_with_features['is_bot'].value_counts()}")
    print(data_with_features.head())
