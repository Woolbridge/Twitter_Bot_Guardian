# test_precise.py
import sys
sys.path.append('src')
from precise_x_parser import PreciseXParser

def test_precise():
    print("🧪 Testing precise X.com parser...")
    
    parser = PreciseXParser(debug_mode=True)
    
    test_users = ["barcelona", "elonmusk", "cristiano"]
    
    for username in test_users:
        print(f"\n🎯 Testing @{username}")
        result = parser.crawl_profile(username)
        
        if result and result.get('user_data'):
            user_data = result['user_data']
            print(f"✅ Success! Data: {user_data}")
        else:
            print(f"❌ Failed to extract data")

if __name__ == "__main__":
    test_precise()
