import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

class TwitterConfig:
    def __init__(self):
        self.email = os.getenv('TWITTER_EMAIL')
        self.username = os.getenv('TWITTER_USERNAME') 
        self.password = os.getenv('TWITTER_PASSWORD')
        
    async def get_client(self):
        """Initialise et retourne le client Twikit"""
        try:
            from twikit import Client
            client = Client('en-US')
            
            if self.email and self.password:
                await client.login(
                    auth_info_1=self.email,
                    auth_info_2=self.username,
                    password=self.password
                )
                print("✅ Connecté à Twitter avec Twikit")
            else:
                print("⚠️  Identifiants Twitter non configurés")
                print("💡 Créez un fichier .env avec:")
                print("   TWITTER_EMAIL=votre_email")
                print("   TWITTER_USERNAME=votre_username") 
                print("   TWITTER_PASSWORD=votre_password")
            
            return client
        except ImportError:
            print("❌ Twikit non installé. Installez-le avec:")
            print("   pip install twikit")
            return None
        except Exception as e:
            print(f"❌ Erreur connexion Twikit: {e}")
            return None

class SyncTwikitClient:
    def __init__(self):
        self.config = TwitterConfig()
        self.client = None
        
    async def setup_async(self):
        """Setup asynchrone du client"""
        self.client = await self.config.get_client()
        return self.client is not None
    
    def setup(self):
        """Setup synchrone du client"""
        try:
            return asyncio.run(self.setup_async())
        except Exception as e:
            print(f"❌ Erreur setup Twikit: {e}")
            return False
    
    async def get_user_by_screen_name_async(self, username):
        """Récupère un utilisateur par son nom d'écran"""
        if not self.client:
            return None
        
        try:
            user = await self.client.get_user_by_screen_name(username)
            return user
        except Exception as e:
            print(f"❌ Erreur récupération user {username}: {e}")
            return None
    
    def get_user_by_screen_name(self, username):
        """Version synchrone pour récupérer un utilisateur"""
        try:
            return asyncio.run(self.get_user_by_screen_name_async(username))
        except Exception as e:
            print(f"❌ Erreur récupération user {username}: {e}")
            return None
