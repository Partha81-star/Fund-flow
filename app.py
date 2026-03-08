import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from utils.data_generator import generate_sample_data
from utils.fraud_detector import FraudDetector
from utils.graph_analyzer import GraphAnalyzer
from utils.chatbot import FraudDetectionChatbot
import json

# Page configuration
st.set_page_config(
    page_title="Fund Flow Intelligence System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .alert-high {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #f44336;
    }
    .alert-medium {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff9800;
    }
    .alert-low {
        background-color: #e8f5e9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'transactions' not in st.session_state:
    st.session_state.transactions = None
if 'accounts' not in st.session_state:
    st.session_state.accounts = None
if 'fraud_detector' not in st.session_state:
    st.session_state.fraud_detector = None
if 'graph_analyzer' not in st.session_state:
    st.session_state.graph_analyzer = None
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = FraudDetectionChatbot()
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def load_data():
    """Load or generate sample data"""
    with st.spinner("Generating intelligent sample data..."):
        accounts, transactions = generate_sample_data()
        st.session_state.accounts = accounts
        st.session_state.transactions = transactions
        st.session_state.fraud_detector = FraudDetector(transactions, accounts)
        st.session_state.graph_analyzer = GraphAnalyzer(transactions, accounts)
        st.session_state.data_loaded = True

def main():
    st.markdown('<h1 class="main-header">🔍 Fund Flow Intelligence System</h1>', unsafe_allow_html=True)
    st.markdown("### AI-Powered Fraud Detection & Fund Tracking Platform")
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/000000/bank-building.png", width=80)
        st.title("Navigation")
        
        page = st.radio(
            "Select Module",
            ["🏠 Dashboard", "🕸️ Network Analysis", "🎯 Fraud Detection", 
             "📊 Pattern Analysis", "📝 Case Reports", "💬 AI Assistant"]
        )
        
        st.divider()
        
        if not st.session_state.data_loaded:
            if st.button("🚀 Load Data", use_container_width=True):
                load_data()
                st.success("Data loaded successfully!")
                st.rerun()
        else:
            st.success("✅ System Active")
            if st.button("🔄 Refresh Data", use_container_width=True):
                load_data()
                st.rerun()
        
        st.divider()
        st.info("**System Status**\n\n✓ Real-time monitoring\n✓ ML models active\n✓ Graph analytics ready")
    
    if not st.session_state.data_loaded:
        st.warning("⚠️ Please load data from the sidebar to begin analysis")
        return
    
    # Route to different pages
    if page == "🏠 Dashboard":
        show_dashboard()
    elif page == "🕸️ Network Analysis":
        show_network_analysis()
    elif page == "🎯 Fraud Detection":
        show_fraud_detection()
    elif page == "📊 Pattern Analysis":
        show_pattern_analysis()
    elif page == "📝 Case Reports":
        show_case_reports()
    elif page == "💬 AI Assistant":
        show_chatbot()

def show_dashboard():
    """Main dashboard with key metrics and alerts"""
    st.header("Executive Dashboard")
    
    transactions = st.session_state.transactions
    accounts = st.session_state.accounts
    fraud_detector = st.session_state.fraud_detector
    
    # Detect fraud
    fraud_scores = fraud_detector.detect_fraud()
    high_risk = fraud_scores[fraud_scores['risk_level'] == 'HIGH']
    medium_risk = fraud_scores[fraud_scores['risk_level'] == 'MEDIUM']
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Transactions",
            f"{len(transactions):,}",
            f"+{len(transactions[transactions['timestamp'] > (datetime.now() - timedelta(days=1))])} today"
        )
    
    with col2:
        total_volume = transactions['amount'].sum()
        st.metric(
            "Total Volume",
            f"${total_volume:,.0f}",
            f"${transactions[transactions['timestamp'] > (datetime.now() - timedelta(days=1))]['amount'].sum():,.0f} today"
        )
    
    with col3:
        st.metric(
            "High Risk Alerts",
            len(high_risk),
            delta=f"{len(high_risk)} critical",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            "Active Accounts",
            len(accounts),
            f"{len(accounts[accounts['status'] == 'active'])} active"
        )
    
    st.divider()
    
    # Risk distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Risk Distribution")
        risk_counts = fraud_scores['risk_level'].value_counts()
        fig = px.pie(
            values=risk_counts.values,
            names=risk_counts.index,
            color=risk_counts.index,
            color_discrete_map={'HIGH': '#f44336', 'MEDIUM': '#ff9800', 'LOW': '#4caf50'},
            hole=0.4
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Transaction Volume Trend")
        daily_volume = transactions.groupby(transactions['timestamp'].dt.date)['amount'].sum().reset_index()
        fig = px.line(daily_volume, x='timestamp', y='amount', markers=True)
        fig.update_layout(height=300, xaxis_title="Date", yaxis_title="Volume ($)")
        st.plotly_chart(fig, use_container_width=True)
    
    # High priority alerts
    st.subheader("🚨 High Priority Alerts")
    if len(high_risk) > 0:
        for idx, alert in high_risk.head(5).iterrows():
            with st.expander(f"⚠️ Alert #{alert['account_id']} - Risk Score: {alert['fraud_score']:.2f}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Account:** {alert['account_id']}")
                    st.write(f"**Risk Level:** {alert['risk_level']}")
                with col2:
                    st.write(f"**Fraud Score:** {alert['fraud_score']:.2f}")
                    st.write(f"**Patterns:** {', '.join(alert['patterns'])}")
                with col3:
                    if st.button(f"Investigate", key=f"inv_{idx}"):
                        st.info("Investigation module would open here")
    else:
        st.success("No high-risk alerts at this time")

def show_network_analysis():
    """Network graph visualization"""
    st.header("Fund Flow Network Analysis")
    
    graph_analyzer = st.session_state.graph_analyzer
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.subheader("Analysis Options")
        analysis_type = st.selectbox(
            "Select Analysis",
            ["Complete Network", "Suspicious Clusters", "High-Value Flows", "Circular Transactions"]
        )
        
        min_amount = st.slider("Minimum Transaction Amount", 0, 50000, 5000)
        max_nodes = st.slider("Maximum Nodes to Display", 10, 100, 50)
        
        if st.button("Generate Network Graph", use_container_width=True):
            st.session_state.generate_graph = True
    
    with col1:
        st.subheader("Interactive Network Visualization")
        
        if 'generate_graph' in st.session_state and st.session_state.generate_graph:
            with st.spinner("Building network graph..."):
                fig = graph_analyzer.create_network_graph(
                    min_amount=min_amount,
                    max_nodes=max_nodes,
                    analysis_type=analysis_type
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Click 'Generate Network Graph' to visualize fund flows")
    
    # Network metrics
    st.divider()
    st.subheader("Network Metrics")
    
    metrics = graph_analyzer.calculate_network_metrics()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Nodes", metrics['total_nodes'])
    with col2:
        st.metric("Total Edges", metrics['total_edges'])
    with col3:
        st.metric("Avg Connections", f"{metrics['avg_degree']:.1f}")
    with col4:
        st.metric("Suspicious Clusters", metrics['clusters'])

def show_fraud_detection():
    """Detailed fraud detection analysis"""
    st.header("Advanced Fraud Detection")
    
    fraud_detector = st.session_state.fraud_detector
    fraud_scores = fraud_detector.detect_fraud()
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        risk_filter = st.multiselect(
            "Risk Level",
            ["HIGH", "MEDIUM", "LOW"],
            default=["HIGH", "MEDIUM"]
        )
    with col2:
        pattern_filter = st.multiselect(
            "Fraud Pattern",
            ["Rapid Layering", "Circular Transaction", "Structuring", "Dormant Activation", "Profile Mismatch"],
            default=[]
        )
    with col3:
        min_score = st.slider("Minimum Fraud Score", 0.0, 1.0, 0.5)
    
    # Filter data
    filtered_scores = fraud_scores[fraud_scores['risk_level'].isin(risk_filter)]
    filtered_scores = filtered_scores[filtered_scores['fraud_score'] >= min_score]
    
    if pattern_filter:
        filtered_scores = filtered_scores[
            filtered_scores['patterns'].apply(lambda x: any(p in x for p in pattern_filter))
        ]
    
    st.subheader(f"Detected Cases: {len(filtered_scores)}")
    
    # Display results
    for idx, row in filtered_scores.iterrows():
        risk_class = f"alert-{row['risk_level'].lower()}"
        with st.container():
            st.markdown(f'<div class="{risk_class}">', unsafe_allow_html=True)
            col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
            
            with col1:
                st.write(f"**Account ID:** {row['account_id']}")
                st.write(f"**Risk Level:** {row['risk_level']}")
            
            with col2:
                st.write(f"**Fraud Score:** {row['fraud_score']:.3f}")
                st.write(f"**Transaction Count:** {row['transaction_count']}")
            
            with col3:
                st.write(f"**Total Amount:** ${row['total_amount']:,.2f}")
                st.write(f"**Patterns:** {', '.join(row['patterns'][:2])}")
            
            with col4:
                if st.button("📋 Report", key=f"report_{idx}"):
                    st.session_state.selected_case = row
                    st.success("Case selected for reporting")
            
            st.markdown('</div>', unsafe_allow_html=True)
            st.write("")

def show_pattern_analysis():
    """Pattern analysis and insights"""
    st.header("Fraud Pattern Analysis")
    
    fraud_detector = st.session_state.fraud_detector
    transactions = st.session_state.transactions
    
    tab1, tab2, tab3 = st.tabs(["Temporal Patterns", "Amount Patterns", "Behavioral Patterns"])
    
    with tab1:
        st.subheader("Transaction Timing Analysis")
        
        # Hourly distribution
        transactions['hour'] = transactions['timestamp'].dt.hour
        hourly_dist = transactions.groupby('hour').size()
        
        fig = px.bar(x=hourly_dist.index, y=hourly_dist.values, 
                     labels={'x': 'Hour of Day', 'y': 'Transaction Count'},
                     title="Transaction Distribution by Hour")
        st.plotly_chart(fig, use_container_width=True)
        
        # Day of week
        transactions['day'] = transactions['timestamp'].dt.day_name()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_dist = transactions.groupby('day').size().reindex(day_order)
        
        fig = px.bar(x=day_dist.index, y=day_dist.values,
                     labels={'x': 'Day of Week', 'y': 'Transaction Count'},
                     title="Transaction Distribution by Day")
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.subheader("Amount Distribution Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.histogram(transactions, x='amount', nbins=50,
                             title="Transaction Amount Distribution")
            fig.update_layout(xaxis_title="Amount ($)", yaxis_title="Frequency")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Structuring detection (amounts just below threshold)
            threshold = 10000
            near_threshold = transactions[
                (transactions['amount'] >= threshold * 0.8) & 
                (transactions['amount'] < threshold)
            ]
            
            st.metric("Potential Structuring Cases", len(near_threshold))
            st.write(f"Transactions between ${threshold * 0.8:,.0f} and ${threshold:,.0f}")
            
            if len(near_threshold) > 0:
                fig = px.scatter(near_threshold, x='timestamp', y='amount',
                               title="Potential Structuring Transactions")
                st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Behavioral Pattern Detection")
        
        patterns = fraud_detector.detect_patterns()
        
        for pattern_type, cases in patterns.items():
            with st.expander(f"{pattern_type} - {len(cases)} cases detected"):
                if len(cases) > 0:
                    st.dataframe(cases.head(10), use_container_width=True)
                else:
                    st.info("No cases detected for this pattern")

def show_case_reports():
    """Generate investigation reports"""
    st.header("Case Report Generator")
    
    fraud_detector = st.session_state.fraud_detector
    fraud_scores = fraud_detector.detect_fraud()
    
    st.subheader("Select Case for Report")
    
    high_risk_cases = fraud_scores[fraud_scores['risk_level'] == 'HIGH']
    
    if len(high_risk_cases) > 0:
        selected_account = st.selectbox(
            "Select Account",
            high_risk_cases['account_id'].tolist()
        )
        
        if st.button("Generate FIU Report", use_container_width=True):
            case_data = fraud_scores[fraud_scores['account_id'] == selected_account].iloc[0]
            
            report = fraud_detector.generate_fiu_report(selected_account, case_data)
            
            st.success("Report Generated Successfully!")
            
            # Display report
            st.markdown("---")
            st.markdown(f"### Financial Intelligence Unit Report")
            st.markdown(f"**Report ID:** {report['report_id']}")
            st.markdown(f"**Generated:** {report['timestamp']}")
            st.markdown(f"**Priority:** {report['priority']}")
            
            st.markdown("#### Case Summary")
            st.write(report['summary'])
            
            st.markdown("#### Account Details")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Account ID:** {report['account_id']}")
                st.write(f"**Risk Score:** {report['risk_score']:.3f}")
            with col2:
                st.write(f"**Transaction Count:** {report['transaction_count']}")
                st.write(f"**Total Amount:** ${report['total_amount']:,.2f}")
            
            st.markdown("#### Detected Patterns")
            for pattern in report['patterns']:
                st.write(f"- {pattern}")
            
            st.markdown("#### Recommendations")
            for rec in report['recommendations']:
                st.write(f"- {rec}")
            
            # Download button
            report_json = json.dumps(report, indent=2, default=str)
            st.download_button(
                "📥 Download Report (JSON)",
                report_json,
                file_name=f"FIU_Report_{selected_account}_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
    else:
        st.info("No high-risk cases available for reporting")

def show_chatbot():
    """AI-powered chatbot assistant"""
    st.header("💬 AI Fraud Detection Assistant")
    
    st.markdown("""
    Ask me anything about:
    - Fraud detection patterns and alerts
    - Transaction analysis and trends
    - System metrics and statistics
    - Investigation recommendations
    """)
    
    # Chat interface
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"**You:** {message['content']}")
            else:
                st.markdown(f"**Assistant:** {message['content']}")
            st.markdown("---")
    
    # Input
    user_input = st.text_input("Ask a question:", key="chat_input")
    
    col1, col2 = st.columns([1, 5])
    with col1:
        send_button = st.button("Send", use_container_width=True)
    
    if send_button and user_input:
        # Add user message
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input
        })
        
        # Get context
        context = {
            'transactions': st.session_state.transactions,
            'accounts': st.session_state.accounts,
            'fraud_scores': st.session_state.fraud_detector.detect_fraud()
        }
        
        # Get response
        response = st.session_state.chatbot.get_response(user_input, context)
        
        # Add assistant message
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response
        })
        
        st.rerun()
    
    # Quick questions
    st.subheader("Quick Questions")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("How many high-risk alerts?", use_container_width=True):
            st.session_state.chat_history.append({
                'role': 'user',
                'content': "How many high-risk alerts are there?"
            })
            st.rerun()
        
        if st.button("What are common fraud patterns?", use_container_width=True):
            st.session_state.chat_history.append({
                'role': 'user',
                'content': "What are the most common fraud patterns detected?"
            })
            st.rerun()
    
    with col2:
        if st.button("Show transaction trends", use_container_width=True):
            st.session_state.chat_history.append({
                'role': 'user',
                'content': "What are the current transaction trends?"
            })
            st.rerun()
        
        if st.button("Explain risk scoring", use_container_width=True):
            st.session_state.chat_history.append({
                'role': 'user',
                'content': "How does the risk scoring system work?"
            })
            st.rerun()

if __name__ == "__main__":
    main()
