# 🔍 Fund Flow Intelligence System

An AI-powered fraud detection and fund tracking platform for banking institutions. This system uses advanced graph analytics, machine learning, and pattern recognition to identify suspicious fund flow patterns and generate comprehensive investigation reports.

## 🌟 Key Features

### 1. **Real-Time Fraud Detection**
- Multi-layered fraud detection using ML and rule-based approaches
- Detects 7+ fraud patterns including:
  - Rapid Layering (Quick movement through multiple accounts)
  - Circular Transactions (Round-tripping)
  - Structuring (Breaking amounts below thresholds)
  - Dormant Account Activation
  - Profile Mismatch
  - High Velocity Transactions
  - Amount Anomalies

### 2. **Interactive Network Visualization**
- Graph-based fund flow mapping
- Interactive network graphs with Plotly
- Identify suspicious clusters and central hubs
- Trace complete fund paths between accounts

### 3. **Advanced Analytics Dashboard**
- Executive dashboard with key metrics
- Real-time risk distribution
- Transaction volume trends
- High-priority alert system

### 4. **Pattern Analysis**
- Temporal pattern detection
- Amount distribution analysis
- Behavioral pattern recognition
- Statistical anomaly detection

### 5. **FIU Report Generation**
- Automated Financial Intelligence Unit reports
- Evidence package compilation
- Investigation recommendations
- Downloadable JSON reports

### 6. **AI-Powered Chatbot**
- Natural language query interface
- Context-aware responses
- Quick insights and recommendations
- System statistics on demand

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

4. Open your browser to `http://localhost:8501`

## 📊 Usage Guide

### Getting Started

1. **Load Data**: Click "Load Data" in the sidebar to generate sample banking data
2. **Navigate Modules**: Use the sidebar to switch between different analysis modules
3. **Explore Alerts**: Review high-risk alerts on the dashboard
4. **Investigate**: Use network analysis to visualize fund flows
5. **Generate Reports**: Create FIU reports for suspicious cases

### Module Overview

#### 🏠 Dashboard
- Overview of system metrics
- High-priority alerts
- Risk distribution charts
- Transaction volume trends

#### 🕸️ Network Analysis
- Interactive fund flow visualization
- Network metrics and statistics
- Suspicious cluster identification
- Customizable filters

#### 🎯 Fraud Detection
- Detailed fraud case analysis
- Multi-criteria filtering
- Pattern-based detection
- Risk scoring breakdown

#### 📊 Pattern Analysis
- Temporal pattern analysis
- Amount distribution insights
- Behavioral anomaly detection
- Structuring identification

#### 📝 Case Reports
- FIU report generation
- Evidence compilation
- Investigation recommendations
- Downloadable reports

#### 💬 AI Assistant
- Natural language queries
- Quick insights
- System statistics
- Investigation guidance

## 🎯 Fraud Detection Methodology

### Risk Scoring System

The system calculates a comprehensive fraud score (0-1) based on multiple indicators:

| Pattern | Weight | Description |
|---------|--------|-------------|
| Rapid Layering | 0.30 | Multiple quick transfers through accounts |
| Circular Transactions | 0.35 | Round-tripping of funds |
| Structuring | 0.25 | Breaking amounts below thresholds |
| Dormant Activation | 0.40 | Sudden use of inactive accounts |
| Profile Mismatch | 0.30 | Behavior inconsistent with profile |
| High Velocity | 0.30 | Unusual transaction frequency |
| Amount Anomaly | 0.30 | Statistical outliers |

### Risk Levels

- **HIGH** (Score ≥ 0.70): Immediate investigation required
- **MEDIUM** (Score 0.40-0.69): Enhanced monitoring needed
- **LOW** (Score < 0.40): Normal risk profile

## 🏆 Competition-Winning Features

1. **AI-Powered Chatbot**: Natural language interface for instant insights
2. **Interactive Graph Visualization**: 3D network mapping of fund flows
3. **Real-Time Pattern Detection**: ML-based anomaly detection
4. **Automated Report Generation**: One-click FIU reports
5. **Multi-Dimensional Analysis**: Temporal, behavioral, and statistical
6. **User-Friendly Interface**: Intuitive Streamlit dashboard
7. **Comprehensive Coverage**: 7+ fraud pattern detectors
8. **Evidence Trail**: Complete transaction history tracking

## 🔧 Technical Architecture

### Technology Stack
- **Frontend**: Streamlit
- **Visualization**: Plotly, NetworkX
- **ML/Analytics**: Scikit-learn, Pandas, NumPy
- **Graph Analysis**: NetworkX
- **Data Generation**: Faker

### System Components

```
app.py                  # Main Streamlit application
├── utils/
│   ├── data_generator.py    # Sample data generation
│   ├── fraud_detector.py    # Fraud detection engine
│   ├── graph_analyzer.py    # Network analysis
│   └── chatbot.py           # AI assistant
```

## 📈 Sample Data

The system generates realistic sample data including:
- 100 bank accounts with varied profiles
- 5000+ transactions with injected fraud patterns
- Multiple account types (Savings, Current, Business, Investment)
- Various transaction channels (Online, Mobile, ATM, Branch, Wire)

## 🔒 Security & Compliance

- Fraud pattern detection aligned with FATF guidelines
- FIU reporting format compliance
- Customer due diligence (CDD) integration
- Suspicious Transaction Report (STR) generation

## 🎨 User Interface Highlights

- Clean, professional design
- Color-coded risk levels
- Interactive charts and graphs
- Responsive layout
- Real-time updates
- Export capabilities

## 📝 Future Enhancements

- Integration with real banking systems
- Advanced ML models (Deep Learning)
- Real-time streaming analytics
- Mobile application
- Multi-language support
- Blockchain integration for audit trails

## 🤝 Support

For questions or issues, please refer to the AI Assistant within the application or review the documentation.

## 📄 License

This is a demonstration project for educational and competition purposes.

---

**Built with ❤️ for Financial Crime Prevention**
