import pandas as pd
import numpy as np
import joblib
import sys
import os

class BotDetector:
    def __init__(self, model_path="models/best_model.joblib", scaler_path="models/scaler.joblib"):
        self.model = joblib.load(model_path)
        self.scaler = joblib.load(scaler_path)
        
    def predict_single_account(self, account_data):
        """Prédit si un compte unique est un bot"""
        # Créer un DataFrame avec les données du compte
        df = pd.DataFrame([account_data])
        
        # Créer les features (comme dans data_loader)
        df = self._create_features(df)
        
        # Préparer les features pour la prédiction
        features = self._prepare_features(df)
        
        # Faire la prédiction
        prediction = self.model.predict(features)[0]
        probability = self.model.predict_proba(features)[0]
        
        return {
            'is_bot': bool(prediction),
            'bot_probability': probability[1],  # Probabilité d'être un bot
            'human_probability': probability[0],  # Probabilité d'être humain
            'confidence': max(probability)
        }
    
    def _create_features(self, df):
        """Crée les features comme dans data_loader"""
        df = df.copy()
        
        # Features de ratio
        df['followers_friends_ratio'] = df['followers_count'] / (df['friends_count'] + 1)
        df['tweets_per_day'] = df['statuses_count'] / (df['account_age_days'] + 1)
        df['engagement_ratio'] = df['favourites_count'] / (df['statuses_count'] + 1)
        
        # Features booléennes
        df['has_default_profile'] = df['default_profile'].astype(int)
        df['has_default_image'] = df['default_profile_image'].astype(int)
        df['is_verified'] = df['verified'].astype(int)
        
        # Nettoyage
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.fillna(0)
        
        return df
    
    def _prepare_features(self, df):
        """Prépare les features pour le modèle"""
        feature_columns = [
            'followers_count', 'friends_count', 'statuses_count', 
            'favourites_count', 'listed_count', 'account_age_days',
            'followers_friends_ratio', 'tweets_per_day', 'engagement_ratio',
            'has_default_profile', 'has_default_image', 'is_verified'
        ]
        
        X = df[feature_columns]
        
        # Appliquer la même normalisation que pendant l'entraînement
        numerical_features = ['followers_count', 'friends_count', 'statuses_count', 
                             'favourites_count', 'listed_count', 'account_age_days',
                             'followers_friends_ratio', 'tweets_per_day', 'engagement_ratio']
        
        X[numerical_features] = self.scaler.transform(X[numerical_features])
        
        return X

# Exemple d'utilisation
if __name__ == "__main__":
    # Initialiser le détecteur
    detector = BotDetector()
    
    # Exemple de compte à analyser
    test_account = {
        'followers_count': 1500,
        'friends_count': 50,
        'statuses_count': 50000,
        'favourites_count': 100,
        'listed_count': 5,
        'default_profile': True,
        'default_profile_image': True,
        'verified': False,
        'account_age_days': 365
    }
    
    # Faire la prédiction
    result = detector.predict_single_account(test_account)
    
    print("🔍 Résultat de l'analyse:")
    print(f"🤖 Est un bot: {result['is_bot']}")
    print(f"📊 Probabilité d'être un bot: {result['bot_probability']:.2%}")
    print(f"👤 Probabilité d'être humain: {result['human_probability']:.2%}")
    print(f"🎯 Confiance: {result['confidence']:.2%}")
    
    # Interprétation
    if result['is_bot']:
        print("🚨 ALERTE: Ce compte semble être un bot!")
    else:
        print("✅ Ce compte semble être humain")
