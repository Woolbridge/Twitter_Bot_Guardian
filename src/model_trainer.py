import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
from sklearn.svm import SVC
import joblib
import os

class ModelTrainer:
    def __init__(self):
        self.models = {}
        self.results = {}
        self.scaler = StandardScaler()
        
    def prepare_data(self, df):
        """Prépare les données pour l'entraînement"""
        # Sélection des features
        feature_columns = [
            'followers_count', 'friends_count', 'statuses_count', 
            'favourites_count', 'listed_count', 'account_age_days',
            'followers_friends_ratio', 'tweets_per_day', 'engagement_ratio',
            'has_default_profile', 'has_default_image', 'is_verified'
        ]
        
        X = df[feature_columns]
        y = df['is_bot']
        
        # Vérification que les données sont suffisantes
        if len(X) < 10:
            raise ValueError("Dataset trop petit pour l'entraînement")
        
        # Normalisation des features numériques
        numerical_features = ['followers_count', 'friends_count', 'statuses_count', 
                             'favourites_count', 'listed_count', 'account_age_days',
                             'followers_friends_ratio', 'tweets_per_day', 'engagement_ratio']
        
        X[numerical_features] = self.scaler.fit_transform(X[numerical_features])
        
        return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    def train_models(self, X_train, X_test, y_train, y_test):
        """Entraîne plusieurs modèles et les compare"""
        
        models = {
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'XGBoost': xgb.XGBClassifier(random_state=42, eval_metric='logloss'),
        }
        
        for name, model in models.items():
            print(f"Entraînement de {name}...")
            model.fit(X_train, y_train)
            self.models[name] = model
            
            # Évaluation
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            self.results[name] = {
                'model': model,
                'accuracy': accuracy,
                'predictions': y_pred,
                'feature_importance': getattr(model, 'feature_importances_', None)
            }
            
            print(f"{name} - Accuracy: {accuracy:.4f}")
            print(classification_report(y_test, y_pred))
            print("---")
        
        return self.results
    
    def get_best_model(self):
        """Retourne le meilleur modèle basé sur l'accuracy"""
        if not self.results:
            return None
        
        best_model_name = max(self.results.items(), key=lambda x: x[1]['accuracy'])[0]
        return self.results[best_model_name]['model'], best_model_name
    
    def save_best_model(self, filename="best_model.joblib"):
        """Sauvegarde le meilleur modèle"""
        best_model, model_name = self.get_best_model()
        
        if best_model:
            models_dir = "models"
            os.makedirs(models_dir, exist_ok=True)
            
            model_path = os.path.join(models_dir, filename)
            joblib.dump(best_model, model_path)
            print(f"✅ Meilleur modèle ({model_name}) sauvegardé: {model_path}")
            
            # Sauvegarde aussi le scaler
            scaler_path = os.path.join(models_dir, "scaler.joblib")
            joblib.dump(self.scaler, scaler_path)
            print(f"✅ Scaler sauvegardé: {scaler_path}")
        else:
            print("❌ Aucun modèle à sauvegarder")

if __name__ == "__main__":
    from data_loader import DataLoader
    
    # Test du pipeline
    try:
        loader = DataLoader()
        trainer = ModelTrainer()
        
        data = loader.load_sample_data()
        print(f"📊 Dataset chargé: {data.shape[0]} échantillons")
        print(f"🎯 Distribution des classes: {data['is_bot'].value_counts().to_dict()}")
        
        data_with_features = loader.create_features(data)
        print(f"🔧 Features créées: {data_with_features.shape[1]} colonnes")
        
        X_train, X_test, y_train, y_test = trainer.prepare_data(data_with_features)
        print(f"📈 Split des données - Train: {X_train.shape[0]}, Test: {X_test.shape[0]}")
        
        results = trainer.train_models(X_train, X_test, y_train, y_test)
        trainer.save_best_model()
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("💡 Essayez d'augmenter la taille du dataset ou de vérifier la distribution des classes")
