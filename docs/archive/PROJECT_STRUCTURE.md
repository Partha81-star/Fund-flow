# 📁 Project Structure

## Directory Layout

```
fund-flow-intelligence/
│
├── 📄 app.py                          # Main Streamlit application (1,200+ lines)
│   ├── Dashboard module
│   ├── Network Analysis module
│   ├── Fraud Detection module
│   ├── Pattern Analysis module
│   ├── Case Reports module
│   └── AI Assistant module
│
├── 📁 utils/                          # Core utility modules
│   ├── __init__.py                    # Package initializer
│   ├── data_generator.py              # Sample data generation (300+ lines)
│   ├── fraud_detector.py              # Fraud detection engine (400+ lines)
│   ├── graph_analyzer.py              # Network analysis (250+ lines)
│   └── chatbot.py                     # AI assistant (300+ lines)
│
├── 📁 .streamlit/                     # Streamlit configuration
│   └── config.toml                    # Theme and server settings
│
├── 📋 requirements.txt                # Python dependencies
├── 🚀 run.bat                         # Windows startup script
├── ✅ verify_installation.py          # Installation verification script
│
└── 📚 Documentation/
    ├── INDEX.md                       # Documentation index (this helps navigate)
    ├── README.md                      # Main documentation (comprehensive)
    ├── QUICKSTART.md                  # 5-minute quick start guide
    ├── INSTALLATION.md                # Complete installation guide
    ├── FEATURES.md                    # Detailed feature documentation
    ├── PROJECT_SUMMARY.md             # Executive summary
    ├── DEMO_SCRIPT.md                 # Competition demo script
    ├── PRESENTATION_OUTLINE.md        # Presentation guide
    └── TESTING_GUIDE.md               # Testing procedures
```

## File Descriptions

### Core Application Files

#### `app.py` (Main Application)
**Size:** ~1,200 lines  
**Purpose:** Main Streamlit application with all UI components

**Key Components:**
- Page configuration and styling
- Session state management
- 6 main modules:
  1. Dashboard - Executive overview
  2. Network Analysis - Graph visualization
  3. Fraud Detection - Case analysis
  4. Pattern Analysis - Statistical insights
  5. Case Reports - FIU report generation
  6. AI Assistant - Chatbot interface

**Key Functions:**
- `main()` - Application entry point
- `load_data()` - Data initialization
- `show_dashboard()` - Dashboard display
- `show_network_analysis()` - Network visualization
- `show_fraud_detection()` - Fraud case display
- `show_pattern_analysis()` - Pattern analysis
- `show_case_reports()` - Report generation
- `show_chatbot()` - AI assistant interface

### Utility Modules

#### `utils/data_generator.py`
**Size:** ~300 lines  
**Purpose:** Generate realistic sample banking data

**Key Functions:**
- `generate_sample_data()` - Main data generation
- Creates 100 accounts with varied profiles
- Generates 5000+ transactions
- Injects fraud patterns:
  - Rapid layering (10 accounts)
  - Circular transactions (5 groups)
  - Structuring (8 accounts)
  - Dormant activation (5 accounts)
  - Profile mismatch (10 accounts)

**Output:**
- `accounts_df` - Account information DataFrame
- `transactions_df` - Transaction records DataFrame

#### `utils/fraud_detector.py`
**Size:** ~400 lines  
**Purpose:** Advanced fraud detection engine

**Key Classes:**
- `FraudDetector` - Main detection class

**Key Methods:**
- `detect_fraud()` - Main detection pipeline
- `_detect_rapid_layering()` - Layering detection
- `_detect_circular_transactions()` - Circular flow detection
- `_detect_structuring()` - Structuring detection
- `_detect_dormant_activation()` - Dormant account detection
- `_detect_profile_mismatch()` - Profile mismatch detection
- `_check_velocity()` - Transaction velocity analysis
- `_detect_amount_anomaly()` - Statistical anomaly detection
- `detect_patterns()` - Pattern aggregation
- `generate_fiu_report()` - Report generation

**Algorithms:**
- Multi-factor risk scoring
- Statistical outlier detection
- Time-series analysis
- Pattern matching

#### `utils/graph_analyzer.py`
**Size:** ~250 lines  
**Purpose:** Network graph analysis and visualization

**Key Classes:**
- `GraphAnalyzer` - Graph analysis class

**Key Methods:**
- `build_graph()` - Construct network graph
- `create_network_graph()` - Generate visualization
- `calculate_network_metrics()` - Compute statistics
- `find_suspicious_clusters()` - Cluster detection
- `find_central_accounts()` - Hub identification
- `trace_fund_path()` - Path tracing

**Technologies:**
- NetworkX for graph operations
- Plotly for interactive visualization
- Force-directed layout algorithm

#### `utils/chatbot.py`
**Size:** ~300 lines  
**Purpose:** AI-powered chatbot assistant

**Key Classes:**
- `FraudDetectionChatbot` - Chatbot class

**Key Methods:**
- `get_response()` - Main query handler
- `_get_high_risk_summary()` - Alert summaries
- `_get_count_summary()` - Statistics
- `_get_pattern_summary()` - Pattern analysis
- `_get_trend_summary()` - Trend analysis
- `_explain_risk_scoring()` - Scoring explanation
- `_get_recommendations()` - Investigation guidance
- `_get_account_info()` - Account information
- `_get_help()` - Help information

**Capabilities:**
- Natural language understanding
- Context-aware responses
- Pattern recognition
- Statistical analysis

### Configuration Files

#### `requirements.txt`
**Purpose:** Python package dependencies

**Key Packages:**
- streamlit==1.31.0 - Web framework
- pandas==2.1.4 - Data manipulation
- numpy==1.26.3 - Numerical computing
- plotly==5.18.0 - Interactive visualization
- networkx==3.2.1 - Graph analysis
- scikit-learn==1.4.0 - Machine learning
- faker==22.6.0 - Data generation
- scipy==1.12.0 - Scientific computing

#### `.streamlit/config.toml`
**Purpose:** Streamlit configuration

**Settings:**
- Theme colors
- Server configuration
- Port settings
- CORS settings

#### `run.bat`
**Purpose:** Windows startup script

**Function:**
- Displays banner
- Starts Streamlit application
- Handles errors gracefully

#### `verify_installation.py`
**Purpose:** Installation verification

**Checks:**
- Python version (3.8+)
- Package installation
- File presence
- System readiness

### Documentation Files

#### `INDEX.md` (Navigation Hub)
**Purpose:** Documentation navigation and index
**Sections:**
- Getting started guide
- Core documentation links
- Competition materials
- Technical documentation
- Quick reference
- Learning paths

#### `README.md` (Main Documentation)
**Size:** ~500 lines  
**Purpose:** Comprehensive system documentation
**Sections:**
- Feature overview
- Installation instructions
- Usage guide
- Technical architecture
- Competition features

#### `QUICKSTART.md` (Quick Start)
**Purpose:** 5-minute setup and usage guide
**Sections:**
- Installation steps
- First-time usage
- Key features
- Sample workflow
- Troubleshooting

#### `INSTALLATION.md` (Installation Guide)
**Size:** ~400 lines  
**Purpose:** Complete installation documentation
**Sections:**
- System requirements
- Installation methods
- Troubleshooting
- Platform-specific instructions
- Cloud deployment

#### `FEATURES.md` (Feature Documentation)
**Size:** ~350 lines  
**Purpose:** Detailed feature descriptions
**Sections:**
- Core features
- Technical features
- Innovation highlights
- Future roadmap
- Competitive advantages

#### `PROJECT_SUMMARY.md` (Executive Summary)
**Size:** ~400 lines  
**Purpose:** High-level project overview
**Sections:**
- Executive summary
- Technical architecture
- Core features
- Business impact
- Success metrics

#### `DEMO_SCRIPT.md` (Demo Guide)
**Size:** ~350 lines  
**Purpose:** Competition demo script
**Sections:**
- Demo flow (8-10 minutes)
- What to say and show
- Q&A preparation
- Demo tips
- Backup plan

#### `PRESENTATION_OUTLINE.md` (Presentation Guide)
**Size:** ~500 lines  
**Purpose:** Presentation materials
**Sections:**
- Slide deck structure
- Verbal script
- Q&A responses
- Delivery tips
- Success strategies

#### `TESTING_GUIDE.md` (Testing Procedures)
**Size:** ~450 lines  
**Purpose:** Comprehensive testing guide
**Sections:**
- Pre-demo checklist
- Feature testing
- Performance testing
- Troubleshooting
- Success criteria

## File Statistics

### Code Files
- **Total Lines:** ~2,500+ lines of Python code
- **Main Application:** 1,200+ lines
- **Utility Modules:** 1,300+ lines
- **Configuration:** 50+ lines

### Documentation Files
- **Total Files:** 10 documentation files
- **Total Content:** ~3,500+ lines
- **Coverage:** Installation, usage, demo, testing

### Total Project
- **Files:** 20+ files
- **Directories:** 2 main directories
- **Lines of Code:** 2,500+
- **Lines of Documentation:** 3,500+
- **Total Lines:** 6,000+

## Code Organization

### Modular Design
```
User Interface (app.py)
        ↓
Core Modules (utils/)
        ↓
Data Processing → Analysis → Visualization
```

### Data Flow
```
Data Generation → Fraud Detection → Risk Scoring
                        ↓
                Network Analysis → Visualization
                        ↓
                Report Generation → FIU Reports
```

### Module Dependencies
```
app.py
├── utils.data_generator
├── utils.fraud_detector
├── utils.graph_analyzer
└── utils.chatbot
```

## Key Design Patterns

### 1. Separation of Concerns
- UI logic in `app.py`
- Business logic in `utils/`
- Configuration in `.streamlit/`

### 2. Session State Management
- Data persistence across pages
- User interaction tracking
- Chat history maintenance

### 3. Modular Architecture
- Independent utility modules
- Pluggable components
- Easy to extend

### 4. Error Handling
- Graceful degradation
- User-friendly messages
- Comprehensive logging

## Development Guidelines

### Adding New Features
1. Create new function in appropriate `utils/` module
2. Add UI component in `app.py`
3. Update documentation
4. Test thoroughly

### Modifying Existing Features
1. Locate relevant code in `utils/`
2. Make changes
3. Update UI if needed
4. Test all affected features
5. Update documentation

### Adding New Fraud Patterns
1. Add detection method in `fraud_detector.py`
2. Update `detect_fraud()` to include new pattern
3. Add pattern description in `chatbot.py`
4. Update documentation

## File Relationships

```
app.py
├── Imports utils.data_generator
│   └── Generates sample data
├── Imports utils.fraud_detector
│   └── Detects fraud patterns
├── Imports utils.graph_analyzer
│   └── Creates network graphs
└── Imports utils.chatbot
    └── Handles user queries

Documentation Files
├── INDEX.md → Links to all docs
├── README.md → Main reference
├── QUICKSTART.md → Quick start
├── INSTALLATION.md → Setup guide
└── Other guides → Specific topics
```

## Maintenance

### Regular Updates
- Update dependencies in `requirements.txt`
- Refresh documentation
- Add new fraud patterns
- Improve algorithms

### Version Control
- Track changes in all files
- Document modifications
- Maintain backward compatibility

### Testing
- Run `verify_installation.py` after changes
- Test all features
- Verify documentation accuracy

---

## Quick Navigation

**Want to:**
- **Understand the code?** → Start with `app.py`, then explore `utils/`
- **Install the system?** → See `INSTALLATION.md`
- **Use the system?** → See `QUICKSTART.md`
- **Prepare for demo?** → See `DEMO_SCRIPT.md`
- **Find documentation?** → See `INDEX.md`

---

**Project Structure: Clean, Organized, and Ready to Win! 🏆**
