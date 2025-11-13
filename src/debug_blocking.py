# debug_blocking.py
import requests
import sys
sys.path.append('src')
from advanced_stealth_crawler import AdvancedStealthCrawler

async def test_blocking():
    print("🔍 Testing what's blocking us...")
    
    # Test different approaches
    test_users = ["elonmusk", "twitter", "x"]
    
    for username in test_users:
        print(f"\n🎯 Testing @{username}")
        
        # Test direct request
        try:
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            })
            
            response = session.get(f"https://x.com/{username}", timeout=10)
            print(f"📄 Direct request status: {response.status_code}")
            print(f"🔗 Final URL: {response.url}")
            
            # Check for challenge indicators
            if "challenge" in response.url:
                print("🚫 Challenge page detected!")
            
            # Check response content
            if len(response.text) < 1000:
                print("⚠️ Very short response - likely blocked")
            else:
                print(f"✅ Got content ({len(response.text)} chars)")
                
        except Exception as e:
            print(f"💥 Direct request failed: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_blocking())
