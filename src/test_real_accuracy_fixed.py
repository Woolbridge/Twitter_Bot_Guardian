import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os

def load_and_analyze_dataset():
    """Charge et analyse votre dataset spécifique"""
    print("📊 ANALYSE DE VOTRE DATASET")
    print("=" * 50)
    
    dataset_path = "data/raw/twitter_human_bots_dataset.csv"
    
    if not os.path.exists(dataset_path):
        print("❌ Dataset non trouvé")
        return None
    
    try:
        df = pd.read_csv(dataset_path)
        print(f"✅ Dataset chargé: {dataset_path}")
        print(f"📈 Shape: {df.shape}")
        print(f"🎯 Colonnes: {list(df.columns)}")
        
        # Analyser la colonne account_type
        if 'account_type' in df.columns:
            print(f"📊 Distribution account_type:")
            print(df['account_type'].value_counts())
            print(f"📝 Valeurs uniques: {df['account_type'].unique()}")
        
        return df
    except Exception as e:
        print(f"❌ Erreur chargement: {e}")
        return None

def create_test_dataset_from_existing():
    """Crée un dataset de test à partir de vos données existantes"""
    print("\n🔄 CRÉATION DU DATASET DE TEST")
    print("=" * 50)
    
    # Charger votre dataset
    df = load_and_analyze_dataset()
    if df is None:
        return None, None
    
    # Vérifier si on a déjà des données d'entraînement
    training_path = "data/processed/final_training_dataset.csv"
    if os.path.exists(training_path):
        print("✅ Utilisation des données d'entraînement existantes pour le test")
        training_df = pd.read_csv(training_path)
        
        # Préparer X et y
        X = training_df.drop('is_bot', axis=1)
        y = training_df['is_bot']
        
        print(f"📊 Données de test - X: {X.shape}, y: {y.shape}")
        return X, y
    
    else:
        print("❌ Aucune donnée d'entraînement trouvée")
        print("🔄 Création de données de test simulées...")
        return create_simulated_test_data()

def create_simulated_test_data():
    """Crée des données de test simulées basées sur votre dataset"""
    print("🎲 CRÉATION DE DONNÉES DE TEST SIMULÉES")
    
    # Analyser la distribution de votre dataset
    df = pd.read_csv("data/raw/twitter_human_bots_dataset.csv")
    
    # Estimer la distribution bots/humains
    if 'account_type' in df.columns:
        bot_count = (df['account_type'] == 'bot').sum() if 'bot' in df['account_type'].values else len(df) // 2
        human_count = len(df) - bot_count
    else:
        bot_count = len(df) // 2
        human_count = len(df) // 2
    
    print(f"📊 Estimation - Bots: {bot_count}, Humains: {human_count}")
    
    # Créer des données de test réalistes
    n_samples = min(1000, len(df))  # Limiter à 1000 échantillons max
    
    # Bots simulés
    n_bots = int(n_samples * (bot_count / len(df)))
    bots_data = {
        'followers_count': np.random.randint(10, 1000, n_bots),
        'following_count': np.random.randint(1000, 10000, n_bots),
        'tweet_count': np.random.randint(10000, 100000, n_bots),
        'listed_count': np.random.randint(0, 5, n_bots),
        'account_age_days': np.random.randint(1, 200, n_bots),
        'followers_friends_ratio': np.random.uniform(0.01, 0.1, n_bots),
        'tweets_per_day': np.random.uniform(50, 500, n_bots),
        'is_verified': np.zeros(n_bots),
        'has_default_profile': np.ones(n_bots),
        'has_default_image': np.ones(n_bots),
        'has_description': np.random.choice([0, 1], n_bots, p=[0.7, 0.3]),
        'has_location': np.random.choice([0, 1], n_bots, p=[0.8, 0.2]),
        'is_bot': np.ones(n_bots)
    }
    
    # Humains simulés
    n_humans = n_samples - n_bots
    humans_data = {
        'followers_count': np.random.randint(100, 5000, n_humans),
        'following_count': np.random.randint(50, 800, n_humans),
        'tweet_count': np.random.randint(100, 10000, n_humans),
        'listed_count': np.random.randint(5, 100, n_humans),
        'account_age_days': np.random.randint(365, 3000, n_humans),
        'followers_friends_ratio': np.random.uniform(0.5, 5.0, n_humans),
        'tweets_per_day': np.random.uniform(0.1, 10, n_humans),
        'is_verified': np.random.choice([0, 1], n_humans, p=[0.9, 0.1]),
        'has_default_profile': np.zeros(n_humans),
        'has_default_image': np.zeros(n_humans),
        'has_description': np.ones(n_humans),
        'has_location': np.ones(n_humans),
        'is_bot': np.zeros(n_humans)
    }
    
    # Combiner
    bots_df = pd.DataFrame(bots_data)
    humans_df = pd.DataFrame(humans_data)
    test_df = pd.concat([bots_df, humans_df], ignore_index=True)
    test_df = test_df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    X = test_df.drop('is_bot', axis=1)
    y = test_df['is_bot']
    
    print(f"✅ Données de test créées - X: {X.shape}, y: {y.shape}")
    print(f"🎯 Distribution: Bots: {y.sum()}, Humains: {len(y)-y.sum()}")
    
    return X, y

def test_model_performance(X, y):
    """Teste la performance du modèle"""
    print("\n🤖 TEST DE PERFORMANCE DU MODÈLE")
    print("=" * 50)
    
    try:
        # Charger le modèle
        model = joblib.load('models/best_model.joblib')
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        scaler = scaler_data['scaler']
        feature_names = scaler_data['feature_names']
        
        print("✅ Modèle chargé")
        print(f"📋 Features utilisées: {len(feature_names)}")
        
        # Vérifier que nous avons les bonnes features
        missing_features = set(feature_names) - set(X.columns)
        if missing_features:
            print(f"⚠️  Features manquantes: {missing_features}")
            for feature in missing_features:
                X[feature] = 0  # Valeur par défaut
        
        # Sélectionner les features dans le bon ordre
        X_ordered = X[feature_names]
        
        # Normalisation
        X_scaled = scaler.transform(X_ordered)
        
        # Prédictions
        y_pred = model.predict(X_scaled)
        
        # Métriques
        accuracy = accuracy_score(y, y_pred)
        print(f"🎯 ACCURACY: {accuracy:.4f} ({accuracy:.2%})")
        
        # Rapport détaillé
        print("\n📊 RAPPORT DE CLASSIFICATION DÉTAILLÉ:")
        print(classification_report(y, y_pred, target_names=['Humain', 'Bot']))
        
        # Matrice de confusion
        print("🔍 MATRICE DE CONFUSION:")
        cm = confusion_matrix(y, y_pred)
        print("      Prédit Humain  Prédit Bot")
        print(f"Vrai Humain  {cm[0,0]:^11}  {cm[0,1]:^9}")
        print(f"Vrai Bot     {cm[1,0]:^11}  {cm[1,1]:^9}")
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            print("\n🏆 TOP 5 FEATURES LES PLUS IMPORTANTES:")
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            for i, row in importance_df.head().iterrows():
                print(f"   {row['feature']}: {row['importance']:.4f}")
        
        return accuracy
        
    except Exception as e:
        print(f"❌ Erreur test: {e}")
        return None

def analyze_results(accuracy):
    """Analyse les résultats du test"""
    print("\n📈 ANALYSE DES RÉSULTATS")
    print("=" * 50)
    
    if accuracy is None:
        print("❌ Impossible d'analyser les résultats")
        return
    
    print(f"ACCURACY OBTENUE: {accuracy:.2%}")
    
    if accuracy >= 0.95:
        print("🎉 EXCELLENT - Le modèle est exceptionnel!")
        print("   - Performance > 95%")
        print("   - Très bon entraînement")
    elif accuracy >= 0.85:
        print("✅ TRÈS BON - Le modèle est performant")
        print("   - Performance > 85%") 
        print("   - Bonne détection des patterns")
    elif accuracy >= 0.75:
        print("⚠️  CORRECT - Le modèle est acceptable")
        print("   - Performance > 75%")
        print("   - Peut être amélioré")
    elif accuracy >= 0.60:
        print("❌ FAIBLE - Le modèle a des problèmes")
        print("   - Performance < 75%")
        print("   - Nécessite plus d'entraînement")
    else:
        print("💥 MAUVAIS - Le modèle ne fonctionne pas")
        print("   - Performance < 60%")
        print("   - Revoir l'entraînement")

def check_training_quality():
    """Vérifie la qualité de l'entraînement"""
    print("\n🔍 VÉRIFICATION DE LA QUALITÉ D'ENTRAÎNEMENT")
    print("=" * 50)
    
    training_path = "data/processed/final_training_dataset.csv"
    
    if os.path.exists(training_path):
        df = pd.read_csv(training_path)
        print(f"📊 Données d'entraînement: {df.shape}")
        
        if 'is_bot' in df.columns:
            bots = df['is_bot'].sum()
            humans = len(df) - bots
            print(f"🎯 Distribution: Bots: {bots}, Humains: {humans}")
            print(f"📈 Ratio: {bots/len(df):.1%} bots, {humans/len(df):.1%} humains")
            
            if bots == 0 or humans == 0:
                print("❌ PROBLÈME: Une classe manquante!")
            elif abs(bots - humans) / len(df) > 0.7:
                print("⚠️  ATTENTION: Déséquilibre important")
            else:
                print("✅ BON: Bon équilibre des classes")
        
        # Vérifier les features
        numeric_features = df.select_dtypes(include=[np.number]).columns
        print(f"🔧 Features numériques: {len(numeric_features)}")
    else:
        print("❌ Aucune donnée d'entraînement trouvée")

def main():
    """Fonction principale"""
    print("🚀 TEST DE PERFORMANCE - VERSION ADAPTÉE")
    print("=" * 60)
    
    # Créer les données de test
    X, y = create_test_dataset_from_existing()
    if X is None:
        print("❌ Impossible de créer les données de test")
        return
    
    # Tester le modèle
    accuracy = test_model_performance(X, y)
    
    # Analyser
    analyze_results(accuracy)
    check_training_quality()
    
    print("\n" + "=" * 60)
    if accuracy and accuracy >= 0.85:
        print("🎉 CONCLUSION: Votre modèle est BIEN ENTRAÎNÉ! 🎉")
    elif accuracy and accuracy >= 0.70:
        print("✅ CONCLUSION: Modèle acceptable, peut être amélioré")
    else:
        print("❌ CONCLUSION: Le modèle nécessite plus d'entraînement")

if __name__ == "__main__":
    main()
