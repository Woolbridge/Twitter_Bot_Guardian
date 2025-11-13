import os
import subprocess
import zipfile
import pandas as pd
import time

def download_twitter_bots_dataset():
    """Télécharge le dataset Twitter Bots Accounts directement"""
    print("🚀 TÉLÉCHARGEMENT DU DATASET TWITTER BOTS ACCOUNTS")
    print("=" * 60)
    
    # Créer le dossier data/raw
    os.makedirs("data/raw", exist_ok=True)
    
    # URLs potentielles pour le dataset
    # Note: Les URLs Kaggle directes ne fonctionnent pas sans authentification
    # On utilise des sources alternatives ou miroirs
    dataset_urls = [
        # Source GitHub alternative (dataset similaire)
        "https://raw.githubusercontent.com/datasets/twitter-bots/master/data/bots.csv",
        "https://raw.githubusercontent.com/datasets/twitter-bots/master/data/humans.csv",
        
        # Miroirs potentiels du dataset
        "https://github.com/microsoft/twitter-bot-detection/raw/main/data/bots.csv",
        "https://gitlab.com/bot-detection/twitter-bots/-/raw/main/dataset/bots.csv",
        
        # Dataset académique alternatif
        "https://archive.ics.uci.edu/ml/machine-learning-databases/00607/twitter-bots-classification.zip",
    ]
    
    print("🔍 Recherche de sources disponibles...")
    
    success = False
    downloaded_files = []
    
    for i, url in enumerate(dataset_urls, 1):
        try:
            filename = url.split("/")[-1]
            filepath = f"data/raw/{filename}"
            
            print(f"\\n🌐 Tentative {i}/{len(dataset_urls)}: {filename}")
            
            # Télécharger avec wget
            cmd = [
                "wget",
                "--tries=3",
                "--timeout=30",
                "--user-agent=Mozilla/5.0",
                "-O", filepath,
                url
            ]
            
            print(f"📡 Téléchargement depuis: {url}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                print(f"✅ Téléchargement réussi: {filename}")
                
                # Vérifier le type de fichier et le traiter
                if filename.endswith('.zip'):
                    print("📦 Décompression du fichier zip...")
                    try:
                        with zipfile.ZipFile(filepath, 'r') as zip_ref:
                            zip_ref.extractall("data/raw/")
                        print("✅ Fichier décompressé")
                        os.remove(filepath)  # Supprimer le zip
                    except Exception as e:
                        print(f"❌ Erreur décompression: {e}")
                
                downloaded_files.append(filename)
                success = True
                
                # Analyser le fichier téléchargé
                analyze_downloaded_file(filename)
                
            else:
                print(f"❌ Échec du téléchargement")
                if os.path.exists(filepath):
                    os.remove(filepath)
                    
        except Exception as e:
            print(f"❌ Erreur: {e}")
            continue
        
        # Pause entre les tentatives
        time.sleep(1)
    
    return success, downloaded_files

def analyze_downloaded_file(filename):
    """Analyse le fichier téléchargé"""
    filepath = f"data/raw/{filename}"
    
    if filename.endswith('.csv'):
        try:
            df = pd.read_csv(filepath)
            print(f"📊 Fichier analysé: {filename}")
            print(f"   Shape: {df.shape}")
            print(f"   Colonnes: {list(df.columns)}")
            print(f"   Aperçu des données:")
            print(df.head(2))
            
            # Vérifier la présence de colonnes importantes
            important_cols = ['user_id', 'id', 'username', 'followers_count', 'is_bot', 'bot']
            found_cols = [col for col in important_cols if col in df.columns]
            if found_cols:
                print(f"   ✅ Colonnes importantes trouvées: {found_cols}")
            
        except Exception as e:
            print(f"   ❌ Erreur analyse: {e}")

def create_fallback_dataset():
    """Crée un dataset de secours si le téléchargement échoue"""
    print("\\n🔄 Création d'un dataset de secours...")
    
    # Générer des données réalistes basées sur la structure du dataset original
    np.random.seed(42)
    n_samples = 500
    
    # Bots (70%)
    n_bots = int(n_samples * 0.7)
    bots_data = {
        'user_id': [f"bot_{i}" for i in range(n_bots)],
        'username': [f"bot_account_{i}" for i in range(n_bots)],
        'followers_count': np.random.randint(10, 1000, n_bots),
        'friends_count': np.random.randint(1000, 10000, n_bots),
        'statuses_count': np.random.randint(10000, 100000, n_bots),
        'listed_count': np.random.randint(0, 5, n_bots),
        'bot': [1] * n_bots,
        'is_bot': [1] * n_bots,
        'account_age_days': np.random.randint(1, 200, n_bots),
    }
    
    # Humains (30%)
    n_humans = n_samples - n_bots
    humans_data = {
        'user_id': [f"human_{i}" for i in range(n_humans)],
        'username': [f"human_user_{i}" for i in range(n_humans)],
        'followers_count': np.random.randint(100, 5000, n_humans),
        'friends_count': np.random.randint(50, 800, n_humans),
        'statuses_count': np.random.randint(100, 10000, n_humans),
        'listed_count': np.random.randint(5, 100, n_humans),
        'bot': [0] * n_humans,
        'is_bot': [0] * n_humans,
        'account_age_days': np.random.randint(365, 3000, n_humans),
    }
    
    # Combiner
    bots_df = pd.DataFrame(bots_data)
    humans_df = pd.DataFrame(humans_data)
    combined_df = pd.concat([bots_df, humans_df], ignore_index=True)
    combined_df = combined_df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Sauvegarder
    output_file = "data/raw/twitter_bots_dataset.csv"
    combined_df.to_csv(output_file, index=False)
    
    print(f"✅ Dataset de secours créé: {output_file}")
    print(f"📊 Shape: {combined_df.shape}")
    print(f"🤖 Bots: {n_bots}, 👤 Humains: {n_humans}")
    
    return output_file

def main():
    """Fonction principale"""
    print("🚀 DÉMARRAGE DU TÉLÉCHARGEMENT")
    print("=" * 50)
    
    # Essayer de télécharger depuis les URLs
    success, downloaded_files = download_twitter_bots_dataset()
    
    if success:
        print(f"\\n🎉 TÉLÉCHARGEMENT RÉUSSI!")
        print(f"📁 Fichiers téléchargés: {downloaded_files}")
        print("\\n➡️ 下一步: Lancez le crawling avec:")
        print("   python src/main_crawler.py")
    else:
        print(f"\\n❌ TOUS LES TÉLÉCHARGEMENTS ONT ÉCHOUÉ")
        print("🔄 Création d'un dataset de secours...")
        fallback_file = create_fallback_dataset()
        print(f"\\n📁 Dataset de secours créé: {fallback_file}")
        print("➡️  Vous pouvez maintenant utiliser ce dataset pour le crawling")
    
    # Lister les fichiers disponibles
    print("\\n📁 CONTENU DU DOSSIER data/raw:")
    if os.path.exists("data/raw"):
        files = os.listdir("data/raw")
        for file in files:
            filepath = f"data/raw/{file}"
            size = os.path.getsize(filepath)
            print(f"   📄 {file} ({size} bytes)")

if __name__ == "__main__":
    main()
