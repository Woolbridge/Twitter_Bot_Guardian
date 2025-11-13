import joblib
import pandas as pd
import numpy as np

def debug_model():
    """Debug le modèle pour comprendre la structure des features"""
    
    print("🔧 DEBUG DU MODÈLE")
    print("=" * 50)
    
    try:
        # Charger les composants
        model = joblib.load('models/best_model.joblib')
        scaler = joblib.load('models/scaler.joblib')
        results = joblib.load('models/training_results.joblib')
        
        print("✅ Tous les fichiers chargés")
        
        # Informations sur le scaler
        print(f"\n📊 INFORMATION DU SCALER:")
        print(f"  Nombre de features attendues: {scaler.n_features_in_}")
        if hasattr(scaler, 'feature_names_in_'):
            print(f"  Noms des features: {scaler.feature_names_in_}")
        else:
            print("  ℹ️  Pas de noms de features sauvegardés")
        
        # Informations sur le modèle
        print(f"\n🤖 INFORMATION DU MODÈLE:")
        print(f"  Type: {type(model).__name__}")
        if hasattr(model, 'n_features_in_'):
            print(f"  Features attendues: {model.n_features_in_}")
        
        # Charger les données d'entraînement pour voir les features utilisées
        try:
            training_data = pd.read_csv('data/processed/final_training_dataset.csv')
            print(f"\n📈 DONNÉES D'ENTRAÎNEMENT:")
            print(f"  Shape: {training_data.shape}")
            print(f"  Colonnes: {list(training_data.columns)}")
            
            # Features numériques utilisables
            numeric_features = training_data.select_dtypes(include=[np.number]).columns.tolist()
            numeric_features = [f for f in numeric_features if f != 'is_bot']
            print(f"  Features numériques: {numeric_features}")
            print(f"  Nombre: {len(numeric_features)}")
            
        except Exception as e:
            print(f"  ❌ Erreur chargement données: {e}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

def create_correct_test_data():
    """Crée des données de test avec les bonnes features"""
    
    print("\n🎯 CRÉATION DE DONNÉES DE TEST CORRECTES")
    print("=" * 50)
    
    # Features typiques utilisées dans l'entraînement (basé sur votre sortie)
    expected_features = [
        'followers_count', 'following_count', 'tweet_count', 'listed_count',
        'account_age_days', 'followers_friends_ratio', 'tweets_per_day',
        'is_verified', 'has_default_profile', 'has_default_image',
        'has_description', 'has_location'
    ]
    
    # Garder seulement les 9 premières features (comme le scaler)
    used_features = expected_features[:9]
    print(f"Features utilisées: {used_features}")
    
    # Données de test
    test_cases = [
        {
            'name': 'BOT ÉVIDENT',
            'data': [100, 3000, 50000, 1, 30, 0.033, 1666.67, 0, 1]
        },
        {
            'name': 'HUMAIN ÉVIDENT', 
            'data': [1500, 300, 2000, 20, 1000, 5.0, 2.0, 0, 0]
        },
        {
            'name': 'CAS LIMITE',
            'data': [500, 1000, 10000, 10, 200, 0.5, 50.0, 0, 0]
        }
    ]
    
    try:
        model = joblib.load('models/best_model.joblib')
        scaler = joblib.load('models/scaler.joblib')
        
        for test_case in test_cases:
            features = np.array([test_case['data']])
            features_scaled = scaler.transform(features)
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            print(f"\n{test_case['name']}:")
            print(f"  Features: {dict(zip(used_features, test_case['data']))}")
            print(f"  Prediction: {'🚨 BOT' if prediction == 1 else '✅ HUMAIN'}")
            print(f"  Probabilité BOT: {probability[1]:.2%}")
            print(f"  Confiance: {max(probability):.2%}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    debug_model()
    create_correct_test_data()
