import pandas as pd
import os
from twikit_crawler import SmartTwikitCrawler, FallbackCrawler
from data_processor import DataProcessor

def main():
    print("🚀 Démarrage du Twitter Bot Assassin - Version Complète")
    
    # Vérifier si le dataset Kaggle existe
    kaggle_files = [
        "../data/raw/twitter_human_bots_datasets.csv",
        "../data/raw/twitter_human_bots_dataset.csv", 
        "../data/raw/bots.csv"
    ]
    
    dataset_path = None
    for file in kaggle_files:
        if os.path.exists(file):
            dataset_path = file
            break
    
    if dataset_path is None:
        print("❌ Aucun dataset Kaggle trouvé.")
        print("📥 Veuillez d'abord télécharger le dataset:")
        print("   python src/download_kaggle_data.py")
        print("   ou")
        print("   Téléchargez depuis: https://www.kaggle.com/datasets/davidmartngutirrez/twitter-bots-accounts")
        return
    
    print(f"✅ Dataset trouvé: {dataset_path}")
    
    # Option: utiliser Twikit (True) ou fallback (False)
    use_twikit = False  # Mettez à True si Twikit est configuré
    
    if use_twikit:
        print("🎯 Utilisation du crawler Twikit...")
        crawler = SmartTwikitCrawler()
        
        if crawler.initialize():
            crawled_data, original_df = crawler.load_and_crawl_dataset(
                dataset_path, 
                max_accounts=100  # Commencer avec 100 comptes
            )
            
            if crawled_data:
                output_file = crawler.save_crawled_data(crawled_data, "real_crawled_with_labels.csv")
                print(f"✅ Données réelles crawléees: {len(crawled_data)} comptes")
            else:
                print("❌ Échec du crawling, utilisation du fallback")
                use_twikit = False
        else:
            print("❌ Échec initialisation Twikit, utilisation du fallback")
            use_twikit = False
    
    if not use_twikit:
        print("🔧 Utilisation du crawler de secours...")
        crawler = FallbackCrawler()
        crawled_data = crawler.create_realistic_training_data(dataset_path, 500)
        
        # Sauvegarder
        os.makedirs("data/raw/crawled_accounts", exist_ok=True)
        df = pd.DataFrame(crawled_data)
        output_file = "data/raw/crawled_accounts/simulated_with_labels.csv"
        df.to_csv(output_file, index=False)
        print(f"✅ Données simulées créées: {len(crawled_data)} comptes")
    
    # Traitement des données
    print("🔧 Traitement des données pour l'entraînement...")
    processor = DataProcessor()
    
    # Utiliser le fichier créé
    if os.path.exists(output_file):
        # Créer le dataset final
        final_data = processor.create_training_features(pd.read_csv(output_file))
        
        # Sauvegarder le dataset final
        os.makedirs("data/processed", exist_ok=True)
        final_output = "data/processed/final_training_dataset.csv"
        final_data.to_csv(final_output, index=False)
        
        print(f"✅ Dataset final créé: {final_output}")
        print(f"📊 Statistiques finales:")
        print(f"   - Total échantillons: {len(final_data)}")
        print(f"   - Bots: {final_data['is_bot'].sum()}")
        print(f"   - Humains: {len(final_data) - final_data['is_bot'].sum()}")
        print(f"   - Features: {len(final_data.columns)}")
        
    else:
        print("❌ Fichier de données non trouvé")

if __name__ == "__main__":
    main()
