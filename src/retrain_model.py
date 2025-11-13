import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

def check_and_generate_data():
    """Vérifie si les données existent, sinon les génère"""
    data_path = 'data/processed/final_training_dataset.csv'
    
    if not os.path.exists(data_path):
        print("📊 Données non trouvées, génération en cours...")
        try:
            from generate_training_data import generate_realistic_dataset, save_dataset
            df = generate_realistic_dataset(1000)
            save_dataset(df)
            return df
        except Exception as e:
            print(f"❌ Erreur génération données: {e}")
            return None
    else:
        return pd.read_csv(data_path)

def retrain_with_all_features():
    """Ré-entraîne le modèle avec TOUTES les features disponibles"""
    print("🔄 Ré-entraînement avec TOUTES les features...")
    
    # Charger ou générer les données
    df = check_and_generate_data()
    if df is None:
        print("❌ Impossible de charger ou générer les données")
        return None, None, None
    
    print(f"📊 Données chargées: {df.shape}")
    
    # Utiliser TOUTES les features numériques sauf les labels et IDs
    exclude_columns = ['user_id', 'username', 'is_bot', 'original_is_bot', 'data_source', 'verified', 'default_profile', 'default_profile_image']
    
    # Features numériques disponibles
    numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
    feature_columns = [col for col in numeric_features if col not in exclude_columns]
    
    print(f"🎯 Features sélectionnées ({len(feature_columns)}): {feature_columns}")
    
    # Vérifier les valeurs manquantes
    missing = df[feature_columns].isnull().sum()
    if missing.sum() > 0:
        print("⚠️  Valeurs manquantes détectées, remplissage avec 0...")
        df[feature_columns] = df[feature_columns].fillna(0)
    
    X = df[feature_columns]
    y = df['is_bot']
    
    print(f"📈 Features finales: {list(X.columns)}")
    print(f"🔢 Nombre de features: {len(X.columns)}")
    
    # Split des données
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Normalisation
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Entraînement
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_scaled, y_train)
    
    # Évaluation
    accuracy = model.score(X_test_scaled, y_test)
    print(f"✅ Accuracy: {accuracy:.4f}")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\\n🏆 Top 5 features les plus importantes:")
    for i, row in feature_importance.head().iterrows():
        print(f"   {row['feature']}: {row['importance']:.3f}")
    
    # Sauvegarde
    models_dir = "models"
    os.makedirs(models_dir, exist_ok=True)
    
    # Sauvegarder le modèle
    joblib.dump(model, os.path.join(models_dir, 'best_model.joblib'))
    
    # Sauvegarder le scaler AVEC les noms de features
    joblib.dump({
        'scaler': scaler,
        'feature_names': list(X.columns),
        'n_features': len(X.columns),
        'feature_importance': feature_importance.to_dict()
    }, os.path.join(models_dir, 'scaler_with_features.joblib'))
    
    print(f"\\n💾 Modèle sauvegardé avec {len(X.columns)} features")
    print(f"📋 Features: {list(X.columns)}")
    
    return model, scaler, list(X.columns)

if __name__ == "__main__":
    retrain_with_all_features()
