import sys

def check_dependencies():
    print("Checking dependencies...")
    
    # Check Python version
    python_version = sys.version_info
    print(f"✓ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Try to import required packages
    try:
        import telegram
        print(f"✓ python-telegram-bot {telegram.__version__}")
    except ImportError:
        print("✗ python-telegram-bot not installed")
        
    try:
        import dotenv
        print("✓ python-dotenv installed")
    except ImportError:
        print("✗ python-dotenv not installed")
    
    print("\nSetup check complete!")

if __name__ == "__main__":
    check_dependencies()