"""Quick script to download and install ChromeDriver."""
import os
import sys
import platform
import zipfile
import urllib.request
from pathlib import Path


def get_chrome_version():
    """Get installed Chrome version."""
    try:
        if platform.system() == "Windows":
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
            version, _ = winreg.QueryValueEx(key, "version")
            return version.split('.')[0]  # Major version
    except:
        pass
    return None


def download_chromedriver():
    """Download ChromeDriver for Windows."""
    print("🔍 Detecting Chrome version...")
    chrome_version = get_chrome_version()
    
    if not chrome_version:
        print("⚠️ Could not detect Chrome version automatically")
        print("Downloading latest ChromeDriver...")
        version = "131"  # Current latest stable
    else:
        version = chrome_version
        print(f"✓ Chrome version detected: {version}")
    
    # ChromeDriver download URL (new format for Chrome 115+)
    print(f"\n📥 Downloading ChromeDriver for Chrome {version}...")
    
    try:
        # For Chrome 115+ use the new JSON endpoint
        if int(version) >= 115:
            json_url = f"https://googlechromelabs.github.io/chrome-for-testing/latest-versions-per-milestone-with-downloads.json"
            print(f"Fetching from: {json_url}")
            
            with urllib.request.urlopen(json_url) as response:
                import json
                data = json.loads(response.read().decode())
                
                # Get the download URL for Windows
                downloads = data['milestones'][version]['downloads']['chromedriver']
                win64_url = next(d['url'] for d in downloads if d['platform'] == 'win64')
                
                print(f"Download URL: {win64_url}")
                
        else:
            # Legacy ChromeDriver (pre-115)
            win64_url = f"https://chromedriver.storage.googleapis.com/LATEST_RELEASE_{version}"
            with urllib.request.urlopen(win64_url) as response:
                full_version = response.read().decode().strip()
            win64_url = f"https://chromedriver.storage.googleapis.com/{full_version}/chromedriver_win32.zip"
        
        # Download the zip file
        zip_path = Path("chromedriver_win64.zip")
        print(f"Downloading to: {zip_path}")
        
        urllib.request.urlretrieve(win64_url, zip_path)
        print("✓ Download complete!")
        
        # Extract
        print("\n📦 Extracting ChromeDriver...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extract all contents
            zip_ref.extractall()
        
        # Find the chromedriver.exe
        chromedriver_paths = list(Path('.').rglob('chromedriver.exe'))
        if chromedriver_paths:
            chromedriver_exe = chromedriver_paths[0]
            target = Path('chromedriver.exe')
            
            # Move to current directory if not already there
            if chromedriver_exe != target:
                if target.exists():
                    target.unlink()
                chromedriver_exe.rename(target)
            
            print(f"✅ ChromeDriver installed: {target.absolute()}")
        
        # Cleanup
        zip_path.unlink(missing_ok=True)
        
        # Remove extracted folders
        for folder in ['chromedriver-win64', 'chromedriver_win32']:
            folder_path = Path(folder)
            if folder_path.exists():
                import shutil
                shutil.rmtree(folder_path, ignore_errors=True)
        
        print("\n✅ Installation complete!")
        print(f"ChromeDriver is now available at: {Path('chromedriver.exe').absolute()}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nManual Installation:")
        print("1. Go to: https://googlechromelabs.github.io/chrome-for-testing/")
        print("2. Download ChromeDriver for your Chrome version")
        print("3. Extract chromedriver.exe to this directory")


if __name__ == "__main__":
    download_chromedriver()
