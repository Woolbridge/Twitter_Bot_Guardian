import pandas as pd
import numpy as np

def check_feature_consistency():
    """Vérifie la cohérence des features entre l'entraînement et le test"""
    
    print("🔍 VÉRIFICATION DE LA COHÉRENCE DES FEATURES")
    print("=" * 50)
    
    # Charger les données d'entraînement
    df = pd.read_csv('data/processed/final_training_dataset.csv')
    
    print("📊 DONNÉES D'ENTRAÎNEMENT:")
    print(f"  Shape: {df.shape}")
    print(f"  Colonnes: {list(df.columns)}")
    print(f"  Types de données:")
    for col in df.columns:
        print(f"    - {col}: {df[col].dtype}")
    
    # Features numériques disponibles
    numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
    numeric_features = [f for f in numeric_features if f != 'is_bot']
    
    print(f"\\n🎯 FEATURES NUMÉRIQUES DISPONIBLES ({len(numeric_features)}):")
    for feature in numeric_features:
        print(f"  - {feature}")
    
    # Vérifier les valeurs manquantes
    print(f"\\n🔍 VALEURS MANQUANTES:")
    missing = df[numeric_features].isnull().sum()
    for feature, count in missing.items():
        if count > 0:
            print(f"  - {feature}: {count} valeurs manquantes")
    
    # Statistiques descriptives
    print(f"\\n📈 STATISTIQUES DES FEATURES:")
    print(df[numeric_features].describe().round(2))

if __name__ == "__main__":
    check_feature_consistency()
