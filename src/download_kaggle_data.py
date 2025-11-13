import os
import pandas as pd
import kaggle
from kaggle.api.kaggle_api_extended import KaggleApi
import zipfile

def download_twitter_bots_dataset():
    """Télécharge le dataset Twitter Bots depuis Kaggle"""
    print("📥 Téléchargement du dataset Twitter Bots depuis Kaggle...")
    
    try:
        # Initialiser l'API Kaggle
        api = KaggleApi()
        api.authenticate()
        
        # Dataset à télécharger
        dataset = "davidmartngutirrez/twitter-bots-accounts"
        download_path = "data/raw"
        
        # Créer le dossier
        os.makedirs(download_path, exist_ok=True)
        
        # Télécharger le dataset
        print(f"🔍 Recherche du dataset: {dataset}")
        api.dataset_download_files(dataset, path=download_path, unzip=True)
        
        print("✅ Dataset téléchargé et décompressé!")
        
        # Lister les fichiers téléchargés
        files = os.listdir(download_path)
        print(f"📁 Fichiers téléchargés: {files}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur téléchargement Kaggle: {e}")
        print("\\n💡 Solution alternative: Téléchargez manuellement depuis:")
        print("   https://www.kaggle.com/datasets/davidmartngutirrez/twitter-bots-accounts")
        print("   Et placez les fichiers dans data/raw/")
        return False

def inspect_downloaded_data():
    """Inspecte les données téléchargées"""
    print("\\n🔍 Inspection des données téléchargées...")
    
    raw_path = "data/raw"
    if not os.path.exists(raw_path):
        print("❌ Dossier data/raw non trouvé")
        return None
    
    files = os.listdir(raw_path)
    csv_files = [f for f in files if f.endswith('.csv')]
    
    if not csv_files:
        print("❌ Aucun fichier CSV trouvé")
        return None
    
    datasets = {}
    for csv_file in csv_files:
        try:
            filepath = os.path.join(raw_path, csv_file)
            df = pd.read_csv(filepath)
            datasets[csv_file] = df
            print(f"✅ {csv_file}: {df.shape} - Colonnes: {list(df.columns)}")
        except Exception as e:
            print(f"❌ Erreur lecture {csv_file}: {e}")
    
    return datasets

def setup_kaggle():
    """Configure l'API Kaggle"""
    print("🔧 Configuration de Kaggle...")
    
    kaggle_dir = os.path.expanduser("~/.kaggle")
    os.makedirs(kaggle_dir, exist_ok=True)
    
    print("📋 Pour utiliser Kaggle, vous avez besoin:")
    print("1. Allez sur https://www.kaggle.com/ → Account → Create API Token")
    print("2. Téléchargez kaggle.json")
    print("3. Placez-le dans ~/.kaggle/kaggle.json")
    print("4. Exécutez: chmod 600 ~/.kaggle/kaggle.json")
    
    return os.path.exists(os.path.join(kaggle_dir, "kaggle.json"))

if __name__ == "__main__":
    print("🚀 DÉMARRAGE DU TÉLÉCHARGEMENT KAGGLE")
    print("=" * 50)
    
    # Vérifier la configuration Kaggle
    if not setup_kaggle():
        print("❌ Configuration Kaggle manquante")
    else:
        # Télécharger les données
        success = download_twitter_bots_dataset()
        
        if success:
            # Inspecter les données
            datasets = inspect_downloaded_data()
            
            if datasets:
                print("\\n🎉 Données Kaggle prêtes pour le crawling!")
            else:
                print("\\n❌ Aucune donnée valide trouvée")
