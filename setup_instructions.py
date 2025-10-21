#!/usr/bin/env python3
"""
Setup script for Bhu Bharati Web Scraper
This script helps set up the environment and install dependencies
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages from requirements.txt"""
    try:
        print("Installing required packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing packages: {e}")
        return False

def check_chrome():
    """Check if Chrome browser is installed"""
    try:
        # Try to find Chrome executable
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            "/usr/bin/google-chrome",
            "/usr/bin/chromium-browser",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        ]
        
        for path in chrome_paths:
            if os.path.exists(path):
                print("✓ Google Chrome found!")
                return True
        
        print("✗ Google Chrome not found!")
        print("Please install Google Chrome from: https://www.google.com/chrome/")
        return False
        
    except Exception as e:
        print(f"Error checking Chrome: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("BHU BHARATI WEB SCRAPER SETUP")
    print("=" * 60)
    
    print("\n1. Checking Python version...")
    if sys.version_info < (3, 7):
        print("✗ Python 3.7 or higher is required!")
        print(f"Current version: {sys.version}")
        return False
    else:
        print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    print("\n2. Checking Google Chrome...")
    chrome_ok = check_chrome()
    
    print("\n3. Installing Python packages...")
    packages_ok = install_requirements()
    
    print("\n" + "=" * 60)
    if chrome_ok and packages_ok:
        print("✓ SETUP COMPLETE!")
        print("\nYou can now run the scraper with:")
        print("python bhubharati_scraper.py")
    else:
        print("✗ SETUP INCOMPLETE!")
        print("Please resolve the issues above before running the scraper.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
