import subprocess
import sys

def install_dependencies():
    packages = [
        'streamlit', 'pandas', 'numpy', 'scikit-learn', 'joblib',
        'plotly', 'requests', 'beautifulsoup4', 'crawl4ai'
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    
    # Install Playwright separately
    print("Installing Playwright...")
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'playwright'])
    subprocess.check_call([sys.executable, '-m', 'playwright', 'install', 'chromium'])

if __name__ == "__main__":
    install_dependencies()
