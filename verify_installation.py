"""
Installation Verification Script
Run this to check if all dependencies are properly installed
"""

import sys

sys.stdout.reconfigure(encoding="utf-8")

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ ERROR: Python 3.8 or higher is required")
        return False
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'plotly',
        'networkx',
        'sklearn',
        'faker',
        'scipy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'sklearn':
                __import__('sklearn')
            else:
                __import__(package)
            print(f"✓ {package} is installed")
        except ImportError:
            print(f"❌ {package} is NOT installed")
            missing_packages.append(package)
    
    return len(missing_packages) == 0, missing_packages

def check_files():
    """Check if all required files exist"""
    import os
    
    required_files = [
        'app.py',
        'requirements.txt',
        'utils/data_generator.py',
        'utils/fraud_detector.py',
        'utils/graph_analyzer.py',
        'utils/chatbot.py',
        'README.md'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file} exists")
        else:
            print(f"❌ {file} is missing")
            missing_files.append(file)
    
    return len(missing_files) == 0, missing_files

def main():
    print("=" * 60)
    print("Fund Flow Intelligence System - Installation Verification")
    print("=" * 60)
    print()
    
    print("Checking Python version...")
    python_ok = check_python_version()
    print()
    
    print("Checking dependencies...")
    deps_ok, missing_deps = check_dependencies()
    print()
    
    print("Checking required files...")
    files_ok, missing_files = check_files()
    print()
    
    print("=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    if python_ok and deps_ok and files_ok:
        print("✅ All checks passed! You're ready to run the application.")
        print()
        print("To start the application, run:")
        print("  streamlit run app.py")
        print()
        print("Or on Windows, double-click: run.bat")
        return True
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print()
        
        if not python_ok:
            print("→ Install Python 3.8 or higher from python.org")
        
        if not deps_ok:
            print("→ Install missing packages:")
            print(f"  pip install {' '.join(missing_deps)}")
            print("  Or: pip install -r requirements.txt")
        
        if not files_ok:
            print("→ Missing files. Please ensure all project files are present.")
        
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
