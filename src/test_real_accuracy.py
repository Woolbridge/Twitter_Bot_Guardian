import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os

def load_real_dataset():
    """Charge le dataset Kaggle réel pour le test"""
    print("📊 CHARGEMENT DU DATASET RÉEL KAGGLE")
    print("=" * 50)
    
    # Chercher le fichier dataset réel
    possible_files = [
        "data/raw/twitter_human_bots_dataset.csv",
        "data/raw/twitter_human_bots_datasets.csv", 
        "data/raw/bots.csv",
        "data/raw/twitter_bots.csv"
    ]
    
    real_data_path = None
    for file_path in possible_files:
        if os.path.exists(file_path):
            real_data_path = file_path
            break
    
    if real_data_path is None:
        print("❌ Aucun dataset réel trouvé")
        print("📥 Téléchargez-le depuis: https://www.kaggle.com/datasets/davidmartngutirrez/twitter-bots-accounts")
        return None
    
    try:
        df = pd.read_csv(real_data_path)
        print(f"✅ Dataset réel chargé: {real_data_path}")
        print(f"📈 Shape: {df.shape}")
        print(f"🎯 Colonnes: {list(df.columns)}")
        return df
    except Exception as e:
        print(f"❌ Erreur chargement: {e}")
        return None

def prepare_real_features(df):
    """Prépare les features du dataset réel pour le test"""
    print("\n🔧 PRÉPARATION DES FEATURES RÉELLES")
    print("=" * 50)
    
    # Identifier la colonne de label
    label_columns = ['is_bot', 'bot', 'label', 'classification']
    label_column = None
    
    for col in label_columns:
        if col in df.columns:
            label_column = col
            break
    
    if label_column is None:
        print("❌ Aucune colonne de label trouvée")
        return None, None, None
    
    print(f"✅ Colonne de label identifiée: {label_column}")
    print(f"📊 Distribution: {df[label_column].value_counts().to_dict()}")
    
    # Charger les features utilisées par le modèle
    try:
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        model_features = scaler_data['feature_names']
        print(f"🎯 Features du modèle: {len(model_features)}")
        print(f"📋 {model_features}")
    except Exception as e:
        print(f"❌ Erreur chargement features modèle: {e}")
        return None, None, None
    
    # Créer les features manquantes si nécessaire
    df_processed = df.copy()
    
    # Features de ratio
    if 'followers_count' in df.columns and 'friends_count' in df.columns:
        df_processed['followers_friends_ratio'] = df['followers_count'] / (df['friends_count'] + 1)
    if 'statuses_count' in df.columns and 'account_age_days' in df.columns:
        df_processed['tweets_per_day'] = df['statuses_count'] / (df['account_age_days'] + 1)
    
    # Features booléennes
    bool_mappings = {
        'is_verified': ['verified'],
        'has_default_profile': ['default_profile'], 
        'has_default_image': ['default_profile_image'],
        'has_description': ['description'],
        'has_location': ['location']
    }
    
    for target_feature, source_features in bool_mappings.items():
        for source in source_features:
            if source in df.columns:
                df_processed[target_feature] = df[source].astype(int)
                break
    
    # Sélectionner uniquement les features disponibles
    available_features = [f for f in model_features if f in df_processed.columns]
    missing_features = set(model_features) - set(available_features)
    
    print(f"✅ Features disponibles: {len(available_features)}/{len(model_features)}")
    if missing_features:
        print(f"⚠️  Features manquantes: {missing_features}")
        # Ajouter les features manquantes avec des valeurs par défaut
        for feature in missing_features:
            df_processed[feature] = 0
    
    X = df_processed[model_features]
    y = df[label_column]
    
    print(f"📊 Données finales - X: {X.shape}, y: {y.shape}")
    return X, y, model_features

def test_model_accuracy(X, y, feature_names):
    """Teste l'accuracy du modèle sur les données réelles"""
    print("\n🤖 TEST D'ACCURACY SUR DONNÉES RÉELLES")
    print("=" * 50)
    
    try:
        # Charger le modèle et le scaler
        model = joblib.load('models/best_model.joblib')
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        scaler = scaler_data['scaler']
        
        print("✅ Modèle et scaler chargés")
        
        # Normaliser les features
        X_scaled = scaler.transform(X)
        
        # Prédictions
        y_pred = model.predict(X_scaled)
        
        # Métriques
        accuracy = accuracy_score(y, y_pred)
        print(f"🎯 ACCURACY: {accuracy:.4f} ({accuracy:.2%})")
        
        # Rapport de classification
        print("\n📊 RAPPORT DE CLASSIFICATION:")
        print(classification_report(y, y_pred, target_names=['Humain', 'Bot']))
        
        # Matrice de confusion
        print("🔍 MATRICE DE CONFUSION:")
        cm = confusion_matrix(y, y_pred)
        print(cm)
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            print("\n🏆 IMPORTANCE DES FEATURES:")
            feature_importance = pd.DataFrame({
                'feature': feature_names,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            for _, row in feature_importance.head(10).iterrows():
                print(f"   {row['feature']}: {row['importance']:.4f}")
        
        return accuracy
        
    except Exception as e:
        print(f"❌ Erreur test modèle: {e}")
        return None

def analyze_model_performance(accuracy):
    """Analyse la performance du modèle"""
    print("\n📈 ANALYSE DE PERFORMANCE")
    print("=" * 50)
    
    if accuracy is None:
        print("❌ Impossible d'analyser la performance")
        return
    
    if accuracy >= 0.9:
        print("🎉 EXCELLENT! Le modèle est très performant")
        print("   - Accuracy > 90%")
        print("   - Le modèle est bien entraîné sur les patterns réels")
    elif accuracy >= 0.8:
        print("✅ BON! Le modèle est performant") 
        print("   - Accuracy > 80%")
        print("   - Le modèle capture bien les patterns")
    elif accuracy >= 0.7:
        print("⚠️  MOYEN! Le modèle a besoin d'amélioration")
        print("   - Accuracy > 70%")
        print("   - Considérez plus de données d'entraînement")
    else:
        print("❌ FAIBLE! Le modèle n'est pas bien entraîné")
        print("   - Accuracy < 70%")
        print("   - Vérifiez la qualité des données d'entraînement")

def compare_with_expected():
    """Compare avec les performances attendues"""
    print("\n🔍 COMPARAISON AVEC LES PERFORMANCES ATTENDUES")
    print("=" * 50)
    
    try:
        # Charger les résultats d'entraînement
        training_data = pd.read_csv('data/processed/final_training_dataset.csv')
        training_bots = training_data['is_bot'].sum()
        training_humans = len(training_data) - training_bots
        
        print(f"📊 DONNÉES D'ENTRAÎNEMENT:")
        print(f"   - Total: {len(training_data)}")
        print(f"   - Bots: {training_bots} ({training_bots/len(training_data):.1%})")
        print(f"   - Humains: {training_humans} ({training_humans/len(training_data):.1%})")
        
        # Vérifier la qualité des données d'entraînement
        if training_bots == 0 or training_humans == 0:
            print("❌ Problème: Une des classes est manquante dans l'entraînement")
        elif abs(training_bots - training_humans) / len(training_data) > 0.8:
            print("⚠️  Attention: Déséquilibre important des classes")
        else:
            print("✅ Bon équilibre des classes d'entraînement")
            
    except Exception as e:
        print(f"❌ Erreur analyse données entraînement: {e}")

def main():
    """Fonction principale"""
    print("🚀 TEST DE PERFORMANCE SUR DATASET RÉEL")
    print("=" * 60)
    
    # Charger le dataset réel
    real_df = load_real_dataset()
    if real_df is None:
        return
    
    # Préparer les features
    X, y, feature_names = prepare_real_features(real_df)
    if X is None:
        return
    
    # Tester l'accuracy
    accuracy = test_model_accuracy(X, y, feature_names)
    
    # Analyser les résultats
    analyze_model_performance(accuracy)
    compare_with_expected()
    
    print("\n" + "=" * 60)
    if accuracy and accuracy >= 0.8:
        print("🎉 CONCLUSION: Le modèle est BIEN ENTRAÎNÉ!")
    else:
        print("❌ CONCLUSION: Le modèle a besoin d'AMÉLIORATION!")

if __name__ == "__main__":
    main()
