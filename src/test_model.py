import joblib
import pandas as pd
import numpy as np

def load_model_and_features():
    """Charge le modèle et les features de façon cohérente"""
    try:
        # Charger le modèle
        model = joblib.load('models/best_model.joblib')
        
        # Charger le scaler avec les features
        scaler_data = joblib.load('models/scaler_with_features.joblib')
        scaler = scaler_data['scaler']
        feature_names = scaler_data['feature_names']
        feature_importance = scaler_data.get('feature_importance', {})
        
        print(f"✅ Modèle chargé - {len(feature_names)} features")
        print(f"📋 Features: {feature_names}")
        
        return model, scaler, feature_names, feature_importance
        
    except Exception as e:
        print(f"❌ Erreur de chargement: {e}")
        return None, None, None, None

def test_single_account():
    """Teste le modèle sur des comptes exemples avec TOUTES les features"""
    
    model, scaler, feature_names, feature_importance = load_model_and_features()
    if model is None:
        return
    
    print("\\n🔍 TEST DU MODÈLE AVEC TOUTES LES FEATURES")
    print("=" * 50)
    
    # Définir les comptes de test avec TOUTES les features
    test_accounts = [
        {
            'name': '🤖 BOT ÉVIDENT',
            'data': {
                'followers_count': 150,
                'following_count': 5000,
                'tweet_count': 45000,
                'listed_count': 2,
                'account_age_days': 50,
                'has_description': 0,
                'has_location': 0,
                'followers_friends_ratio': 150/5000,
                'tweets_per_day': 45000/50,
                'is_verified': 0,
                'has_default_profile': 1,
                'has_default_image': 1
            }
        },
        {
            'name': '👤 HUMAIN ÉVIDENT', 
            'data': {
                'followers_count': 1200,
                'following_count': 400,
                'tweet_count': 2500,
                'listed_count': 25,
                'account_age_days': 800,
                'has_description': 1,
                'has_location': 1,
                'followers_friends_ratio': 1200/400,
                'tweets_per_day': 2500/800,
                'is_verified': 0,
                'has_default_profile': 0,
                'has_default_image': 0
            }
        }
    ]
    
    for account in test_accounts:
        try:
            print(f"\\n{account['name']}:")
            
            # Créer un DataFrame avec TOUTES les features
            features_df = pd.DataFrame([account['data']])
            
            # Vérifier que nous avons toutes les features nécessaires
            missing_features = set(feature_names) - set(features_df.columns)
            if missing_features:
                print(f"  ⚠️  Features manquantes: {missing_features}")
                for feature in missing_features:
                    features_df[feature] = 0
            
            # Sélectionner les features dans le bon ordre
            features_to_use = features_df[feature_names]
            
            # Transformation
            features_scaled = scaler.transform(features_to_use)
            
            # Prédiction
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            print(f"  Prediction: {'🚨 BOT' if prediction == 1 else '✅ HUMAIN'}")
            print(f"  Probabilité BOT: {probability[1]:.2%}")
            print(f"  Probabilité HUMAIN: {probability[0]:.2%}")
            print(f"  Confiance: {max(probability):.2%}")
            
            # Afficher les features les plus importantes
            if hasattr(model, 'feature_importances_'):
                top_indices = np.argsort(model.feature_importances_)[-5:][::-1]
                top_features = [feature_names[i] for i in top_indices]
                top_scores = [model.feature_importances_[i] for i in top_indices]
                
                print(f"  Top 5 features:")
                for feat, score in zip(top_features, top_scores):
                    print(f"    - {feat}: {score:.3f}")
                
        except Exception as e:
            print(f"  ❌ Erreur: {e}")

if __name__ == "__main__":
    test_single_account()
