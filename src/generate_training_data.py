import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_realistic_dataset(n_samples=1000):
    """Génère un dataset réaliste de comptes Twitter bots et humains"""
    print("🔄 Génération d'un dataset réaliste...")
    
    np.random.seed(42)
    
    # Calculer le nombre de bots et humains (70% bots, 30% humains)
    n_bots = int(n_samples * 0.7)
    n_humans = n_samples - n_bots
    
    bots = []
    humans = []
    
    # Générer des BOTS
    for i in range(n_bots):
        # Patterns typiques des bots
        followers = max(1, int(np.random.exponential(500)))
        following = max(100, int(np.random.exponential(2000)))
        tweets = max(1000, int(np.random.exponential(50000)))
        age_days = np.random.randint(1, 200)  # Comptes récents
        
        bot_data = {
            'user_id': f"bot_{i}_{int(datetime.now().timestamp())}",
            'username': f"bot_account_{i}",
            'followers_count': followers,
            'following_count': following,
            'tweet_count': tweets,
            'listed_count': np.random.randint(0, 5),
            'account_age_days': age_days,
            'verified': False,
            'has_description': np.random.random() < 0.3,  # 30% ont une description
            'has_location': np.random.random() < 0.2,     # 20% ont une localisation
            'default_profile': np.random.random() < 0.8,  # 80% profile par défaut
            'default_profile_image': np.random.random() < 0.7,  # 70% image par défaut
            'is_bot': 1,
            'original_is_bot': 1,
            'data_source': 'generated_bot',
            # Features calculées
            'followers_friends_ratio': followers / (following + 1),
            'tweets_per_day': tweets / (age_days + 1),
            'engagement_ratio': np.random.exponential(0.01),  # Faible engagement
            'is_verified': 0,
            'has_default_profile': 1 if np.random.random() < 0.8 else 0,
            'has_default_image': 1 if np.random.random() < 0.7 else 0
        }
        bots.append(bot_data)
    
    # Générer des HUMAINS
    for i in range(n_humans):
        # Patterns typiques des humains
        followers = max(10, int(np.random.exponential(1000)))
        following = max(10, int(np.random.exponential(500)))
        tweets = max(10, int(np.random.exponential(5000)))
        age_days = np.random.randint(365, 5000)  # Comptes anciens
        
        human_data = {
            'user_id': f"human_{i}_{int(datetime.now().timestamp())}",
            'username': f"human_user_{i}",
            'followers_count': followers,
            'following_count': following,
            'tweet_count': tweets,
            'listed_count': np.random.randint(5, 100),
            'account_age_days': age_days,
            'verified': np.random.random() < 0.1,  # 10% vérifiés
            'has_description': np.random.random() < 0.9,  # 90% ont une description
            'has_location': np.random.random() < 0.8,     # 80% ont une localisation
            'default_profile': np.random.random() < 0.1,  # 10% profile par défaut
            'default_profile_image': np.random.random() < 0.05,  # 5% image par défaut
            'is_bot': 0,
            'original_is_bot': 0,
            'data_source': 'generated_human',
            # Features calculées
            'followers_friends_ratio': followers / (following + 1),
            'tweets_per_day': tweets / (age_days + 1),
            'engagement_ratio': np.random.exponential(0.1),  # Bon engagement
            'is_verified': 1 if np.random.random() < 0.1 else 0,
            'has_default_profile': 1 if np.random.random() < 0.1 else 0,
            'has_default_image': 1 if np.random.random() < 0.05 else 0
        }
        humans.append(human_data)
    
    # Combiner et mélanger
    all_data = bots + humans
    df = pd.DataFrame(all_data)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    print(f"✅ Dataset généré: {len(df)} échantillons")
    print(f"🤖 Bots: {len(bots)}, 👤 Humains: {len(humans)}")
    
    return df

def save_dataset(df, filename="final_training_dataset.csv"):
    """Sauvegarde le dataset généré"""
    os.makedirs('data/processed', exist_ok=True)
    filepath = f'data/processed/{filename}'
    df.to_csv(filepath, index=False)
    print(f"💾 Dataset sauvegardé: {filepath}")
    return filepath

def analyze_dataset(df):
    """Analyse le dataset généré"""
    print("\n📊 ANALYSE DU DATASET:")
    print(f"Shape: {df.shape}")
    print(f"Colonnes: {list(df.columns)}")
    print(f"Distribution des classes:")
    print(df['is_bot'].value_counts())
    
    print("\n📈 STATISTIQUES DES BOTS vs HUMAINS:")
    bot_stats = df[df['is_bot'] == 1].describe()
    human_stats = df[df['is_bot'] == 0].describe()
    
    print("\n🤖 BOTS (moyenne):")
    print(f"  Followers: {bot_stats['followers_count']['mean']:.1f}")
    print(f"  Amis: {bot_stats['following_count']['mean']:.1f}")
    print(f"  Tweets: {bot_stats['tweet_count']['mean']:.1f}")
    print(f"  Âge: {bot_stats['account_age_days']['mean']:.1f} jours")
    print(f"  Tweets/jour: {bot_stats['tweets_per_day']['mean']:.1f}")
    
    print("\n👤 HUMAINS (moyenne):")
    print(f"  Followers: {human_stats['followers_count']['mean']:.1f}")
    print(f"  Amis: {human_stats['following_count']['mean']:.1f}")
    print(f"  Tweets: {human_stats['tweet_count']['mean']:.1f}")
    print(f"  Âge: {human_stats['account_age_days']['mean']:.1f} jours")
    print(f"  Tweets/jour: {human_stats['tweets_per_day']['mean']:.1f}")

if __name__ == "__main__":
    # Générer un dataset de 1000 échantillons
    df = generate_realistic_dataset(1000)
    save_dataset(df)
    analyze_dataset(df)
    
    print("\n🎉 Dataset prêt pour l'entraînement!")
