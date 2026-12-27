# 🚀 Quick Start Guide

## Installation (5 minutes)

### Step 1: Install Python
Make sure you have Python 3.8+ installed. Check with:
```bash
python --version
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
streamlit run app.py
```

Or on Windows, simply double-click `run.bat`

### Step 4: Open Browser
The application will automatically open at `http://localhost:8501`

## First Time Usage

### 1. Load Sample Data
- Click the "🚀 Load Data" button in the sidebar
- Wait for data generation (takes ~10 seconds)
- You'll see "✅ System Active" when ready

### 2. Explore the Dashboard
- View key metrics: Total transactions, volume, alerts
- Check the risk distribution pie chart
- Review high-priority alerts

### 3. Try Network Analysis
- Navigate to "🕸️ Network Analysis"
- Adjust filters (minimum amount, max nodes)
- Click "Generate Network Graph"
- Hover over nodes and edges for details

### 4. Review Fraud Cases
- Go to "🎯 Fraud Detection"
- Filter by risk level (HIGH, MEDIUM, LOW)
- Click on cases to see details
- Use "📋 Report" button to select for reporting

### 5. Generate FIU Report
- Navigate to "📝 Case Reports"
- Select a high-risk account
- Click "Generate FIU Report"
- Download the JSON report

### 6. Ask the AI Assistant
- Go to "💬 AI Assistant"
- Try quick questions or type your own
- Examples:
  - "How many high-risk alerts?"
  - "What are common fraud patterns?"
  - "Show transaction trends"

## Key Features to Try

### 🎯 Fraud Pattern Detection
The system detects 7 types of fraud:
1. **Rapid Layering** - Quick transfers through multiple accounts
2. **Circular Transactions** - Money returning to source
3. **Structuring** - Amounts just below $10,000 threshold
4. **Dormant Activation** - Inactive accounts suddenly active
5. **Profile Mismatch** - Low-risk profile, high-value transactions
6. **High Velocity** - Too many transactions too fast
7. **Amount Anomaly** - Statistical outliers

### 📊 Interactive Visualizations
- Network graphs with zoom and pan
- Pie charts for risk distribution
- Line charts for trends
- Bar charts for patterns

### 💬 AI Chatbot Queries
Try asking:
- "How many high-risk alerts are there?"
- "What are the most common fraud patterns?"
- "What are the current transaction trends?"
- "How does the risk scoring system work?"
- "What should I investigate first?"

## Tips for Best Experience

1. **Start with Dashboard** - Get an overview first
2. **Use Filters** - Narrow down to relevant data
3. **Explore Network** - Visual patterns are easier to spot
4. **Ask the Chatbot** - Quick insights without clicking around
5. **Generate Reports** - Document your findings

## Troubleshooting

### Application won't start
- Check Python version: `python --version` (need 3.8+)
- Reinstall dependencies: `pip install -r requirements.txt --upgrade`

### Data not loading
- Click "🔄 Refresh Data" in sidebar
- Check console for error messages

### Graphs not showing
- Try adjusting filter values
- Reduce "Maximum Nodes" if too many

### Slow performance
- Reduce the number of nodes in network graph
- Filter transactions by higher minimum amount

## Sample Workflow

### Investigating a Fraud Case

1. **Dashboard** → Identify high-risk alert
2. **Fraud Detection** → Filter for HIGH risk, review details
3. **Network Analysis** → Visualize the account's connections
4. **Pattern Analysis** → Check temporal and amount patterns
5. **Case Reports** → Generate FIU report
6. **AI Assistant** → Ask for investigation recommendations

## Next Steps

- Explore all 6 modules
- Try different filter combinations
- Generate multiple reports
- Use the chatbot for insights
- Review the README.md for detailed documentation

## Need Help?

- Use the AI Assistant (💬 tab)
- Check README.md for detailed docs
- Review code comments in source files

---

**Ready to detect fraud? Let's go! 🚀**
