# 💻 Installation Guide

## System Requirements

### Minimum Requirements
- **Operating System:** Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python:** Version 3.8 or higher
- **RAM:** 4GB minimum (8GB recommended)
- **Storage:** 500MB free space
- **Browser:** Chrome, Firefox, Edge, or Safari (latest version)
- **Internet:** Required for initial setup

### Recommended Specifications
- **RAM:** 8GB or more
- **CPU:** Multi-core processor
- **Storage:** 1GB free space
- **Display:** 1920x1080 or higher resolution

## Installation Methods

### Method 1: Standard Installation (Recommended)

#### Step 1: Install Python

**Windows:**
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run the installer
3. ✅ **IMPORTANT:** Check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation:
```bash
python --version
```

**macOS:**
```bash
# Using Homebrew
brew install python3

# Verify
python3 --version
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip

# Verify
python3 --version
```

#### Step 2: Download Project Files

**Option A: Download ZIP**
1. Download the project ZIP file
2. Extract to your desired location
3. Open terminal/command prompt in that folder

**Option B: Git Clone (if using Git)**
```bash
git clone [repository-url]
cd fund-flow-intelligence
```

#### Step 3: Install Dependencies

**Windows:**
```bash
pip install -r requirements.txt
```

**macOS/Linux:**
```bash
pip3 install -r requirements.txt
```

**If you encounter permission errors:**
```bash
# Windows
pip install --user -r requirements.txt

# macOS/Linux
pip3 install --user -r requirements.txt
```

#### Step 4: Verify Installation

```bash
python verify_installation.py
```

Expected output:
```
============================================================
Fund Flow Intelligence System - Installation Verification
============================================================

Checking Python version...
✓ Python version: 3.x.x

Checking dependencies...
✓ streamlit is installed
✓ pandas is installed
✓ numpy is installed
✓ plotly is installed
✓ networkx is installed
✓ sklearn is installed
✓ faker is installed
✓ scipy is installed

Checking required files...
✓ app.py exists
✓ requirements.txt exists
✓ utils/data_generator.py exists
✓ utils/fraud_detector.py exists
✓ utils/graph_analyzer.py exists
✓ utils/chatbot.py exists
✓ README.md exists

============================================================
VERIFICATION SUMMARY
============================================================
✅ All checks passed! You're ready to run the application.
```

#### Step 5: Run the Application

**Windows:**
```bash
# Option 1: Command line
streamlit run app.py

# Option 2: Double-click
run.bat
```

**macOS/Linux:**
```bash
streamlit run app.py
```

The application will automatically open in your default browser at `http://localhost:8501`

### Method 2: Virtual Environment (Advanced)

Using a virtual environment is recommended for isolated installations.

#### Windows

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

#### macOS/Linux

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip3 install -r requirements.txt

# Run application
streamlit run app.py
```

To deactivate the virtual environment:
```bash
deactivate
```

### Method 3: Conda Environment (Alternative)

If you use Anaconda or Miniconda:

```bash
# Create conda environment
conda create -n fraud-detection python=3.9

# Activate environment
conda activate fraud-detection

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

## Troubleshooting Installation

### Issue 1: Python Not Found

**Error:** `'python' is not recognized as an internal or external command`

**Solution:**
1. Ensure Python is installed
2. Add Python to PATH:
   - Windows: Reinstall Python with "Add to PATH" checked
   - macOS/Linux: Add to `.bashrc` or `.zshrc`:
     ```bash
     export PATH="/usr/local/bin/python3:$PATH"
     ```

### Issue 2: pip Not Found

**Error:** `'pip' is not recognized`

**Solution:**
```bash
# Windows
python -m pip install --upgrade pip

# macOS/Linux
python3 -m pip install --upgrade pip
```

### Issue 3: Permission Denied

**Error:** `Permission denied` or `Access denied`

**Solution:**
```bash
# Use --user flag
pip install --user -r requirements.txt

# Or use sudo (Linux/macOS only)
sudo pip3 install -r requirements.txt
```

### Issue 4: Package Installation Fails

**Error:** `Failed building wheel for [package]`

**Solution:**
```bash
# Upgrade pip and setuptools
pip install --upgrade pip setuptools wheel

# Try installing again
pip install -r requirements.txt

# If still fails, install packages individually
pip install streamlit
pip install pandas
pip install numpy
# ... etc
```

### Issue 5: SSL Certificate Error

**Error:** `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution:**
```bash
# Windows
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt

# Or upgrade certifi
pip install --upgrade certifi
```

### Issue 6: Port Already in Use

**Error:** `Port 8501 is already in use`

**Solution:**
```bash
# Use a different port
streamlit run app.py --server.port 8502

# Or find and kill the process using port 8501
# Windows
netstat -ano | findstr :8501
taskkill /PID [PID_NUMBER] /F

# macOS/Linux
lsof -ti:8501 | xargs kill -9
```

### Issue 7: Module Not Found

**Error:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
# Ensure you're in the correct environment
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Verify installation
pip list
```

## Post-Installation Setup

### 1. First Run

After installation, follow these steps:

1. **Start the application:**
   ```bash
   streamlit run app.py
   ```

2. **Load sample data:**
   - Click "🚀 Load Data" in the sidebar
   - Wait 10-15 seconds for data generation
   - Verify "✅ System Active" appears

3. **Test features:**
   - Navigate through all 6 modules
   - Generate a network graph
   - Ask the chatbot a question
   - Generate a sample report

### 2. Configuration (Optional)

Edit `.streamlit/config.toml` to customize:

```toml
[theme]
primaryColor="#1f77b4"        # Change primary color
backgroundColor="#ffffff"      # Change background
secondaryBackgroundColor="#f0f2f6"
textColor="#262730"
font="sans serif"

[server]
port = 8501                   # Change port
headless = true               # Run without browser auto-open
enableCORS = false
```

### 3. Performance Optimization

For better performance:

```bash
# Increase memory limit (if needed)
streamlit run app.py --server.maxUploadSize 1000

# Disable file watcher (for production)
streamlit run app.py --server.fileWatcherType none
```

## Updating the Application

### Update Dependencies

```bash
# Update all packages
pip install --upgrade -r requirements.txt

# Update specific package
pip install --upgrade streamlit
```

### Update Application Files

1. Download new version
2. Backup your current installation
3. Replace files (keep your data if any)
4. Restart the application

## Uninstallation

### Remove Application

```bash
# Simply delete the project folder
rm -rf fund-flow-intelligence/  # macOS/Linux
rmdir /s fund-flow-intelligence\  # Windows
```

### Remove Dependencies (Optional)

```bash
# If using virtual environment, just delete it
rm -rf venv/  # macOS/Linux
rmdir /s venv\  # Windows

# If installed globally, uninstall packages
pip uninstall streamlit pandas numpy plotly networkx scikit-learn faker scipy
```

## Docker Installation (Advanced)

For containerized deployment:

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

### Build and Run

```bash
# Build image
docker build -t fraud-detection .

# Run container
docker run -p 8501:8501 fraud-detection
```

## Cloud Deployment

### Streamlit Cloud (Free)

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Deploy with one click

### Heroku

```bash
# Create Procfile
echo "web: streamlit run app.py --server.port $PORT" > Procfile

# Deploy
heroku create
git push heroku main
```

### AWS/Azure/GCP

Refer to respective cloud provider documentation for Python web app deployment.

## Getting Help

### Resources
- **Documentation:** README.md
- **Quick Start:** QUICKSTART.md
- **Testing:** TESTING_GUIDE.md
- **FAQ:** Check common issues above

### Support Channels
- Check error messages in terminal
- Review browser console (F12)
- Verify all files are present
- Ensure Python version is correct
- Try reinstalling dependencies

### Reporting Issues

When reporting issues, include:
1. Operating system and version
2. Python version (`python --version`)
3. Error message (full text)
4. Steps to reproduce
5. Output of `pip list`

## Next Steps

After successful installation:

1. ✅ Read [QUICKSTART.md](QUICKSTART.md) for usage guide
2. ✅ Review [FEATURES.md](FEATURES.md) for feature details
3. ✅ Check [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for demo preparation
4. ✅ Run [TESTING_GUIDE.md](TESTING_GUIDE.md) tests
5. ✅ Start exploring the application!

---

**Installation Complete! Ready to detect fraud! 🚀**
