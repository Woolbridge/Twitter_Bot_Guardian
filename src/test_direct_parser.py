# test_direct_parser.py
import sys
sys.path.append('src')
from x_direct_parser import XDirectParser

def test_parser():
    print("🧪 Testing direct X.com parser...")
    
    parser = XDirectParser(debug_mode=True)
    
    test_users = ["elonmusk", "twitter", "x"]
    
    for username in test_users:
        print(f"\n🎯 Testing @{username}")
        user_data = parser.extract_user_data(username)
        
        if user_data:
            print(f"✅ Success! Data: {user_data}")
        else:
            print(f"❌ Failed to extract data")

if __name__ == "__main__":
    test_parser()
