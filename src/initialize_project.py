import os
import subprocess
import sys

def initialize_project():
    """Initialise tout le projet : données, modèle, etc."""
    print("🚀 INITIALISATION DU PROJET TWITTER BOT ASSASSIN")
    print("=" * 50)
    
    # Vérifier la structure des dossiers
    required_dirs = ['data/raw', 'data/processed', 'models', 'notebooks', 'src', 'dashboard']
    
    for dir_path in required_dirs:
        os.makedirs(dir_path, exist_ok=True)
        print(f"✅ Dossier créé: {dir_path}")
    
    # Générer les données d'entraînement
    print("\n📊 Génération des données d'entraînement...")
    try:
        from generate_training_data import generate_realistic_dataset, save_dataset
        df = generate_realistic_dataset(1000)
        save_dataset(df)
        print("✅ Données d'entraînement générées avec succès!")
    except Exception as e:
        print(f"❌ Erreur génération données: {e}")
        return False
    
    # Entraîner le modèle
    print("\n🤖 Entraînement du modèle...")
    try:
        from retrain_model import retrain_with_all_features
        model, scaler, features = retrain_with_all_features()
        print("✅ Modèle entraîné avec succès!")
    except Exception as e:
        print(f"❌ Erreur entraînement modèle: {e}")
        return False
    
    # Tester le modèle
    print("\n🔍 Test du modèle...")
    try:
        from test_model import test_single_account
        test_single_account()
        print("✅ Modèle testé avec succès!")
    except Exception as e:
        print(f"❌ Erreur test modèle: {e}")
        return False
    
    print("\n🎉 PROJET INITIALISÉ AVEC SUCCÈS!")
    print("📁 Structure créée:")
    print("   - data/processed/final_training_dataset.csv")
    print("   - models/best_model.joblib")
    print("   - models/scaler_with_features.joblib")
    print("\\n🚀 Vous pouvez maintenant lancer le dashboard:")
    print("   streamlit run dashboard/app.py")
    
    return True

if __name__ == "__main__":
    success = initialize_project()
    if not success:
        print("\\n❌ L'initialisation a échoué. Vérifiez les erreurs ci-dessus.")
        sys.exit(1)
