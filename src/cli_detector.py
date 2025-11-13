import argparse
import json
from bot_detector import BotDetector

def main():
    parser = argparse.ArgumentParser(description='Détecteur de Bots Twitter')
    parser.add_argument('--followers', type=int, required=True, help='Nombre de followers')
    parser.add_argument('--friends', type=int, required=True, help='Nombre d\'amis')
    parser.add_argument('--tweets', type=int, required=True, help='Nombre de tweets')
    parser.add_argument('--favorites', type=int, default=0, help='Nombre de favoris')
    parser.add_argument('--listed', type=int, default=0, help='Nombre de listes')
    parser.add_argument('--age', type=int, required=True, help='Âge du compte en jours')
    parser.add_argument('--default-profile', action='store_true', help='Profile par défaut')
    parser.add_argument('--default-image', action='store_true', help='Image par défaut')
    parser.add_argument('--verified', action='store_true', help='Compte vérifié')
    parser.add_argument('--json', action='store_true', help='Sortie en JSON')
    
    args = parser.parse_args()
    
    # Préparer les données du compte
    account_data = {
        'followers_count': args.followers,
        'friends_count': args.friends,
        'statuses_count': args.tweets,
        'favourites_count': args.favorites,
        'listed_count': args.listed,
        'default_profile': args.default_profile,
        'default_profile_image': args.default_image,
        'verified': args.verified,
        'account_age_days': args.age
    }
    
    # Analyser le compte
    detector = BotDetector()
    result = detector.predict_single_account(account_data)
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("\n" + "="*50)
        print("🤖 RÉSULTAT DE L'ANALYSE DE BOT")
        print("="*50)
        print(f"Compte analysé:")
        print(f"  👥 Followers: {args.followers}")
        print(f"  🤝 Amis: {args.friends}")
        print(f"  🐦 Tweets: {args.tweets}")
        print(f"  📅 Âge: {args.age} jours")
        print(f"  ✅ Vérifié: {'Oui' if args.verified else 'Non'}")
        print("\n" + "-"*50)
        print(f"Résultat: {'🚨 BOT DÉTECTÉ' if result['is_bot'] else '✅ COMPTE HUMAIN'}")
        print(f"Probabilité bot: {result['bot_probability']:.2%}")
        print(f"Confiance: {result['confidence']:.2%}")
        print("="*50)

if __name__ == "__main__":
    main()
