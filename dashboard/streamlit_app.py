import streamlit as st
import requests
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sqlite3
import os
from typing import Dict, List, Optional

# Configure Streamlit page
st.set_page_config(
    page_title="Stock AI Agent Dashboard",
    page_icon="📈",
    layout="wide"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

# Database setup
DB_PATH = "stock_analysis.db"

def init_database():
    """Initialize the database for storing analysis history"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create the same tables as StockAIAgent
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_symbol TEXT,
            analysis_date TIMESTAMP,
            sentiment_analysis TEXT,
            technical_analysis TEXT,
            final_recommendation TEXT,
            current_price REAL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_symbol TEXT,
            title TEXT,
            url TEXT,
            published_date TIMESTAMP,
            sentiment_score REAL,
            source TEXT
        )
    ''')
    
    # Also create the enhanced analysis_history table for dashboard features
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_symbol TEXT NOT NULL,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            current_price REAL,
            sentiment_score REAL,
            technical_sentiment TEXT,
            overall_rating TEXT,
            confidence_score REAL,
            risk_assessment TEXT,
            short_term_action TEXT,
            mid_term_action TEXT,
            long_term_action TEXT,
            short_term_return TEXT,
            mid_term_return TEXT,
            long_term_return TEXT,
            support_levels TEXT,
            resistance_levels TEXT,
            target_price_min REAL,
            target_price_max REAL,
            stop_loss REAL,
            news_articles_count INTEGER,
            analysis_data TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def save_analysis_to_db(analysis: Dict):
    """Save analysis results to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Extract key metrics
        sentiment_score = analysis['sentiment_analysis']['sentiment_score']
        technical_sentiment = analysis['technical_analysis']['technical_sentiment']
        overall_rating = analysis['final_recommendation']['overall_rating']
        confidence_score = analysis['final_recommendation']['confidence_score']
        risk_assessment = analysis['final_recommendation']['risk_assessment']
        
        time_recs = analysis['final_recommendation']['time_horizon_recommendations']
        short_term_action = time_recs['short_term']['action']
        mid_term_action = time_recs['mid_term']['action']
        long_term_action = time_recs['long_term']['action']
        short_term_return = time_recs['short_term']['expected_return']
        mid_term_return = time_recs['mid_term']['expected_return']
        long_term_return = time_recs['long_term']['expected_return']
        
        technical = analysis['technical_analysis']
        support_levels = json.dumps(technical['support_levels'])
        resistance_levels = json.dumps(technical['resistance_levels'])
        target_price_min = technical['target_price_range']['min']
        target_price_max = technical['target_price_range']['max']
        stop_loss = analysis['final_recommendation']['stop_loss']
        
        cursor.execute('''
            INSERT INTO analysis_history (
                stock_symbol, current_price, sentiment_score, technical_sentiment,
                overall_rating, confidence_score, risk_assessment,
                short_term_action, mid_term_action, long_term_action,
                short_term_return, mid_term_return, long_term_return,
                support_levels, resistance_levels, target_price_min, target_price_max,
                stop_loss, news_articles_count, analysis_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            analysis['stock_symbol'], analysis['current_price'], sentiment_score,
            technical_sentiment, overall_rating, confidence_score, risk_assessment,
            short_term_action, mid_term_action, long_term_action,
            short_term_return, mid_term_return, long_term_return,
            support_levels, resistance_levels, target_price_min, target_price_max,
            stop_loss, analysis['news_articles_analyzed'], json.dumps(analysis)
        ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Error saving analysis: {e}")
        return False

def get_available_stock_symbols() -> List[str]:
    """Get list of all available stock symbols from database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get from both tables
        cursor.execute('''
            SELECT DISTINCT stock_symbol FROM stock_analysis 
            ORDER BY stock_symbol
        ''')
        stock_symbols = [row[0] for row in cursor.fetchall()]
        
        cursor.execute('''
            SELECT DISTINCT stock_symbol FROM analysis_history 
            ORDER BY stock_symbol
        ''')
        history_symbols = [row[0] for row in cursor.fetchall()]
        
        # Combine and remove duplicates
        all_symbols = list(set(stock_symbols + history_symbols))
        all_symbols.sort()
        
        conn.close()
        return all_symbols
    except Exception as e:
        st.error(f"Error fetching stock symbols: {e}")
        return []

def get_analysis_history(stock_symbol: str, days: int = 30) -> List[Dict]:
    """Get analysis history for a stock"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # First try to get from enhanced analysis_history table
        cursor.execute('''
            SELECT * FROM analysis_history 
            WHERE stock_symbol = ? 
            AND analysis_date >= datetime('now', '-{} days')
            ORDER BY analysis_date DESC
        '''.format(days), (stock_symbol,))
        
        rows = cursor.fetchall()
        
        if rows:
            columns = [description[0] for description in cursor.description]
            history = []
            for row in rows:
                history.append(dict(zip(columns, row)))
            conn.close()
            return history
        
        # If no enhanced data, try to get from stock_analysis table and convert
        cursor.execute('''
            SELECT * FROM stock_analysis 
            WHERE stock_symbol = ? 
            AND analysis_date >= datetime('now', '-{} days')
            ORDER BY analysis_date DESC
        '''.format(days), (stock_symbol,))
        
        rows = cursor.fetchall()
        
        if rows:
            columns = [description[0] for description in cursor.description]
            history = []
            for row in rows:
                row_dict = dict(zip(columns, row))
                
                # Convert stock_analysis format to analysis_history format
                try:
                    sentiment_analysis = json.loads(row_dict.get('sentiment_analysis', '{}'))
                    technical_analysis = json.loads(row_dict.get('technical_analysis', '{}'))
                    final_recommendation = json.loads(row_dict.get('final_recommendation', '{}'))
                    
                    # Create enhanced record
                    enhanced_record = {
                        'id': row_dict['id'],
                        'stock_symbol': row_dict['stock_symbol'],
                        'analysis_date': row_dict['analysis_date'],
                        'current_price': row_dict['current_price'],
                        'sentiment_score': sentiment_analysis.get('sentiment_score', 0.0),
                        'technical_sentiment': technical_analysis.get('technical_sentiment', 'neutral'),
                        'overall_rating': final_recommendation.get('overall_rating', 'hold'),
                        'confidence_score': final_recommendation.get('confidence_score', 0.0),
                        'risk_assessment': final_recommendation.get('risk_assessment', 'medium'),
                        'short_term_action': final_recommendation.get('time_horizon_recommendations', {}).get('short_term', {}).get('action', 'hold'),
                        'mid_term_action': final_recommendation.get('time_horizon_recommendations', {}).get('mid_term', {}).get('action', 'hold'),
                        'long_term_action': final_recommendation.get('time_horizon_recommendations', {}).get('long_term', {}).get('action', 'hold'),
                        'short_term_return': final_recommendation.get('time_horizon_recommendations', {}).get('short_term', {}).get('expected_return', '0%'),
                        'mid_term_return': final_recommendation.get('time_horizon_recommendations', {}).get('mid_term', {}).get('expected_return', '0%'),
                        'long_term_return': final_recommendation.get('time_horizon_recommendations', {}).get('long_term', {}).get('expected_return', '0%'),
                        'support_levels': json.dumps(technical_analysis.get('support_levels', [])),
                        'resistance_levels': json.dumps(technical_analysis.get('resistance_levels', [])),
                        'target_price_min': technical_analysis.get('target_price_range', {}).get('min', 0.0),
                        'target_price_max': technical_analysis.get('target_price_range', {}).get('max', 0.0),
                        'stop_loss': final_recommendation.get('stop_loss', 0.0),
                        'news_articles_count': 0,  # Not available in old format
                        'analysis_data': json.dumps({
                            'stock_symbol': row_dict['stock_symbol'],
                            'analysis_date': row_dict['analysis_date'],
                            'current_price': row_dict['current_price'],
                            'sentiment_analysis': sentiment_analysis,
                            'technical_analysis': technical_analysis,
                            'final_recommendation': final_recommendation
                        })
                    }
                    
                    history.append(enhanced_record)
                except Exception as e:
                    st.warning(f"Could not parse analysis data: {e}")
                    continue
            
            conn.close()
            return history
        
        conn.close()
        return []
        
    except Exception as e:
        st.error(f"Error fetching history: {e}")
        return []

def compare_analyses(current: Dict, previous: Dict) -> Dict:
    """Compare current analysis with previous analysis"""
    comparison = {
        'price_change': current['current_price'] - previous['current_price'],
        'price_change_pct': ((current['current_price'] - previous['current_price']) / previous['current_price']) * 100,
        'sentiment_change': current['sentiment_analysis']['sentiment_score'] - previous['sentiment_analysis']['sentiment_score'],
        'confidence_change': current['final_recommendation']['confidence_score'] - previous['final_recommendation']['confidence_score'],
        'rating_change': current['final_recommendation']['overall_rating'] != previous['final_recommendation']['overall_rating'],
        'technical_change': current['technical_analysis']['technical_sentiment'] != previous['technical_analysis']['technical_sentiment'],
        'days_between': (datetime.fromisoformat(current['analysis_date']) - datetime.fromisoformat(previous['analysis_date'])).days
    }
    
    return comparison

def main():
    # Initialize database
    init_database()
    
    st.title("🤖 Stock AI Agent Dashboard")
    st.markdown("AI-powered stock analysis for Indian markets with historical tracking")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "Single Stock Analysis", 
        "Analysis History", 
        "Comparison View",
        "Portfolio Analysis"
    ])
    
    if page == "Single Stock Analysis":
        single_stock_analysis()
    elif page == "Analysis History":
        analysis_history()
    elif page == "Comparison View":
        comparison_view()
    elif page == "Portfolio Analysis":
        portfolio_analysis()

def single_stock_analysis():
    st.header("📊 Single Stock Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        stock_symbol = st.text_input("Enter Stock Symbol (e.g., RELIANCE.NS)", value="RELIANCE.NS")
    
    with col2:
        days_lookback = st.selectbox("News Lookback Period", [3, 7, 14, 30], index=1)
    
    if st.button("Analyze Stock", type="primary"):
        if stock_symbol:
            with st.spinner("Analyzing stock... This may take a few minutes."):
                try:
                    # Call API
                    response = requests.post(
                        f"{API_BASE_URL}/analyze-stock",
                        json={"stock_symbol": stock_symbol, "days_lookback": days_lookback}
                    )
                    
                    if response.status_code == 200:
                        analysis = response.json()
                        
                        # Save to database
                        if save_analysis_to_db(analysis):
                            st.success("✅ Analysis completed and saved to history!")
                        
                        display_stock_analysis(analysis)
                        
                        # Show comparison with previous analysis
                        show_analysis_comparison(analysis)
                        
                    else:
                        st.error(f"Error: {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to API. Make sure the FastAPI server is running on port 8000.")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

def show_analysis_comparison(current_analysis: Dict):
    """Show comparison with previous analysis"""
    history = get_analysis_history(current_analysis['stock_symbol'], days=30)
    
    if len(history) > 1:
        previous_analysis = json.loads(history[1]['analysis_data'])
        comparison = compare_analyses(current_analysis, previous_analysis)
        
        st.subheader("🔄 Changes from Previous Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            price_change = comparison['price_change']
            price_change_pct = comparison['price_change_pct']
            st.metric(
                "Price Change", 
                f"₹{price_change:.2f}", 
                f"{price_change_pct:.2f}%",
                delta_color="normal" if abs(price_change_pct) < 5 else ("inverse" if price_change_pct < 0 else "normal")
            )
        
        with col2:
            sentiment_change = comparison['sentiment_change']
            st.metric(
                "Sentiment Change", 
                f"{sentiment_change:.3f}",
                delta_color="normal" if sentiment_change > 0 else "inverse"
            )
        
        with col3:
            confidence_change = comparison['confidence_change']
            st.metric(
                "Confidence Change", 
                f"{confidence_change:.3f}",
                delta_color="normal" if confidence_change > 0 else "inverse"
            )
        
        with col4:
            days_between = comparison['days_between']
            st.metric("Days Since Last Analysis", f"{days_between} days")
        
        # Show rating changes
        if comparison['rating_change']:
            st.info(f"📊 Rating changed from {previous_analysis['final_recommendation']['overall_rating'].upper()} to {current_analysis['final_recommendation']['overall_rating'].upper()}")
        
        if comparison['technical_change']:
            st.info(f"📈 Technical sentiment changed from {previous_analysis['technical_analysis']['technical_sentiment'].title()} to {current_analysis['technical_analysis']['technical_sentiment'].title()}")

def display_stock_analysis(analysis):
    """Display comprehensive stock analysis results"""
    
    # Basic Info
    st.subheader(f"Analysis for {analysis['stock_symbol']}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Current Price", f"₹{analysis['current_price']:.2f}")
    
    with col2:
        recommendation = analysis['final_recommendation']['overall_rating']
        st.metric("Overall Rating", recommendation.upper())
    
    with col3:
        confidence = analysis['final_recommendation']['confidence_score']
        st.metric("Confidence Score", f"{confidence:.2f}")
    
    with col4:
        risk = analysis['final_recommendation']['risk_assessment']
        st.metric("Risk Level", risk.upper())
    
    # Time Horizon Recommendations
    st.subheader("🎯 Time Horizon Recommendations")
    
    time_recs = analysis['final_recommendation']['time_horizon_recommendations']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Short Term (1-3 months)**")
        short_term = time_recs['short_term']
        st.write(f"Action: {short_term['action'].upper()}")
        st.write(f"Expected Return: {short_term['expected_return']}")
    
    with col2:
        st.markdown("**Mid Term (3-12 months)**")
        mid_term = time_recs['mid_term']
        st.write(f"Action: {mid_term['action'].upper()}")
        st.write(f"Expected Return: {mid_term['expected_return']}")
    
    with col3:
        st.markdown("**Long Term (1-3 years)**")
        long_term = time_recs['long_term']
        st.write(f"Action: {long_term['action'].upper()}")
        st.write(f"Expected Return: {long_term['expected_return']}")
    
    # Sentiment Analysis
    st.subheader("📰 Sentiment Analysis")
    sentiment = analysis['sentiment_analysis']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Overall Sentiment:** {sentiment['overall_sentiment'].title()}")
        st.write(f"**Sentiment Score:** {sentiment['sentiment_score']:.2f}")
        st.write(f"**Confidence Level:** {sentiment['confidence_level']:.2f}")
    
    with col2:
        st.write("**Key Factors:**")
        for factor in sentiment['key_factors']:
            st.write(f"• {factor}")
    
    # Technical Analysis
    st.subheader("📈 Technical Analysis")
    technical = analysis['technical_analysis']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Technical Sentiment:** {technical['technical_sentiment'].title()}")
        st.write(f"**Risk Level:** {technical['risk_level'].title()}")
        st.write(f"**Target Price Range:** ₹{technical['target_price_range']['min']:.2f} - ₹{technical['target_price_range']['max']:.2f}")
    
    with col2:
        st.write("**Key Observations:**")
        for obs in technical['key_observations']:
            st.write(f"• {obs}")
    
    # Investment Summary
    st.subheader("💡 Investment Summary")
    st.write(f"**Summary:** {sentiment['summary']}")
    
    st.write("**Key Reasons for Recommendation:**")
    for reason in analysis['final_recommendation']['key_reasons']:
        st.write(f"• {reason}")
    
    # Disclaimer
    st.warning("⚠️ " + analysis['final_recommendation']['disclaimer'])

def analysis_history():
    st.header("📅 Analysis History")
    
    # Get available stock symbols
    available_symbols = get_available_stock_symbols()
    
    if not available_symbols:
        st.warning("No analysis history found in database. Run some analyses first!")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Create dropdown with available symbols
        stock_symbol = st.selectbox(
            "Select Stock Symbol",
            options=available_symbols,
            index=0 if available_symbols else None,
            help="Choose from previously analyzed stocks or enter a custom symbol below"
        )
        
        # Allow custom input
        custom_symbol = st.text_input(
            "Or Enter Custom Stock Symbol",
            placeholder="e.g., INFY.NS, WIPRO.NS",
            help="Enter any stock symbol to check if it has analysis history"
        )
        
        # Use custom symbol if provided, otherwise use dropdown selection
        selected_symbol = custom_symbol.strip() if custom_symbol.strip() else stock_symbol
    
    with col2:
        days = st.selectbox("History Period (days)", [7, 30, 60, 90], index=1)
    
    if st.button("Get History", type="primary"):
        if selected_symbol:
            history = get_analysis_history(selected_symbol, days)
            
            if history:
                st.subheader(f"Analysis History for {selected_symbol}")
                
                # Show summary stats
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Analyses", len(history))
                with col2:
                    latest_price = history[0]['current_price']
                    st.metric("Latest Price", f"₹{latest_price:.2f}")
                with col3:
                    latest_rating = history[0]['overall_rating']
                    st.metric("Latest Rating", latest_rating.upper())
                with col4:
                    latest_sentiment = history[0]['sentiment_score']
                    st.metric("Latest Sentiment", f"{latest_sentiment:.3f}")
                
                # Convert to DataFrame for better display
                df = pd.DataFrame(history)
                df['analysis_date'] = pd.to_datetime(df['analysis_date'])
                df = df.sort_values('analysis_date', ascending=False)
                
                # Display key metrics over time
                st.subheader("📊 Key Metrics Over Time")
                
                # Price trend
                fig_price = px.line(df, x='analysis_date', y='current_price', 
                                  title=f'Price Trend for {selected_symbol}',
                                  markers=True)
                fig_price.update_layout(xaxis_title="Date", yaxis_title="Price (₹)")
                st.plotly_chart(fig_price, use_container_width=True)
                
                # Sentiment and confidence trends
                col1, col2 = st.columns(2)
                
                with col1:
                    fig_sentiment = px.line(df, x='analysis_date', y='sentiment_score',
                                          title='Sentiment Score Trend',
                                          markers=True)
                    fig_sentiment.update_layout(xaxis_title="Date", yaxis_title="Sentiment Score")
                    st.plotly_chart(fig_sentiment, use_container_width=True)
                
                with col2:
                    fig_confidence = px.line(df, x='analysis_date', y='confidence_score',
                                           title='Confidence Score Trend',
                                           markers=True)
                    fig_confidence.update_layout(xaxis_title="Date", yaxis_title="Confidence Score")
                    st.plotly_chart(fig_confidence, use_container_width=True)
                
                # Rating changes over time
                st.subheader("📈 Rating Changes Over Time")
                rating_df = df[['analysis_date', 'overall_rating']].copy()
                rating_df['analysis_date'] = rating_df['analysis_date'].dt.strftime('%Y-%m-%d')
                
                # Create a color-coded rating chart
                rating_colors = {
                    'buy': 'green',
                    'strong_buy': 'darkgreen',
                    'hold': 'orange',
                    'sell': 'red',
                    'strong_sell': 'darkred'
                }
                
                fig_rating = px.scatter(rating_df, x='analysis_date', y='overall_rating',
                                      title='Rating Changes Over Time',
                                      color='overall_rating',
                                      color_discrete_map=rating_colors)
                fig_rating.update_layout(xaxis_title="Date", yaxis_title="Rating")
                st.plotly_chart(fig_rating, use_container_width=True)
                
                # Detailed history table
                st.subheader("📋 Detailed Analysis History")
                
                # Select columns to display
                display_columns = [
                    'analysis_date', 'current_price', 'sentiment_score', 
                    'technical_sentiment', 'overall_rating', 'confidence_score',
                    'risk_assessment', 'short_term_action', 'mid_term_action', 'long_term_action'
                ]
                
                display_df = df[display_columns].copy()
                display_df['analysis_date'] = display_df['analysis_date'].dt.strftime('%Y-%m-%d %H:%M')
                display_df['current_price'] = display_df['current_price'].round(2)
                display_df['sentiment_score'] = display_df['sentiment_score'].round(3)
                display_df['confidence_score'] = display_df['confidence_score'].round(3)
                
                st.dataframe(display_df, use_container_width=True)
                
                # Download option
                csv = display_df.to_csv(index=False)
                st.download_button(
                    label="Download History as CSV",
                    data=csv,
                    file_name=f"{selected_symbol}_analysis_history.csv",
                    mime="text/csv"
                )
                
            else:
                st.info(f"No analysis history found for {selected_symbol} in the last {days} days.")
                if selected_symbol not in available_symbols:
                    st.info("💡 Tip: Run an analysis for this stock first to create history!")
        else:
            st.warning("Please select a stock symbol or enter a custom one.")

def comparison_view():
    st.header("🔄 Analysis Comparison")
    
    # Get available stock symbols
    available_symbols = get_available_stock_symbols()
    
    if not available_symbols:
        st.warning("No analysis history found in database. Run some analyses first!")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Create dropdown with available symbols
        stock_symbol = st.selectbox(
            "Select Stock Symbol",
            options=available_symbols,
            index=0 if available_symbols else None,
            help="Choose from previously analyzed stocks"
        )
        
        # Allow custom input
        custom_symbol = st.text_input(
            "Or Enter Custom Stock Symbol",
            placeholder="e.g., INFY.NS, WIPRO.NS",
            help="Enter any stock symbol to check if it has analysis history"
        )
        
        # Use custom symbol if provided, otherwise use dropdown selection
        selected_symbol = custom_symbol.strip() if custom_symbol.strip() else stock_symbol
    
    with col2:
        comparison_days = st.selectbox("Compare with analysis from (days ago)", [1, 3, 7, 14, 30], index=2)
    
    if st.button("Compare Analyses", type="primary"):
        if selected_symbol:
            history = get_analysis_history(selected_symbol, days=comparison_days + 7)
            
            if len(history) >= 2:
                current_analysis = json.loads(history[0]['analysis_data'])
                previous_analysis = json.loads(history[1]['analysis_data'])
                
                comparison = compare_analyses(current_analysis, previous_analysis)
                
                st.subheader(f"Comparison: {selected_symbol}")
                
                # Show analysis dates
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Current Analysis:** {current_analysis['analysis_date']}")
                with col2:
                    st.info(f"**Previous Analysis:** {previous_analysis['analysis_date']}")
                
                # Key changes
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    price_change = comparison['price_change']
                    price_change_pct = comparison['price_change_pct']
                    st.metric(
                        "Price Change",
                        f"₹{price_change:.2f}",
                        f"{price_change_pct:.2f}%",
                        delta_color="normal" if abs(price_change_pct) < 5 else ("inverse" if price_change_pct < 0 else "normal")
                    )
                
                with col2:
                    sentiment_change = comparison['sentiment_change']
                    st.metric(
                        "Sentiment Change",
                        f"{sentiment_change:.3f}",
                        delta_color="normal" if sentiment_change > 0 else "inverse"
                    )
                
                with col3:
                    confidence_change = comparison['confidence_change']
                    st.metric(
                        "Confidence Change",
                        f"{confidence_change:.3f}",
                        delta_color="normal" if confidence_change > 0 else "inverse"
                    )
                
                with col4:
                    days_between = comparison['days_between']
                    st.metric(
                        "Days Between",
                        f"{days_between} days"
                    )
                
                # Detailed comparison
                st.subheader("📊 Detailed Comparison")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Current Analysis**")
                    st.write(f"Date: {current_analysis['analysis_date']}")
                    st.write(f"Price: ₹{current_analysis['current_price']:.2f}")
                    st.write(f"Rating: {current_analysis['final_recommendation']['overall_rating'].upper()}")
                    st.write(f"Sentiment: {current_analysis['sentiment_analysis']['overall_sentiment'].title()}")
                    st.write(f"Technical: {current_analysis['technical_analysis']['technical_sentiment'].title()}")
                    st.write(f"Confidence: {current_analysis['final_recommendation']['confidence_score']:.2f}")
                
                with col2:
                    st.markdown("**Previous Analysis**")
                    st.write(f"Date: {previous_analysis['analysis_date']}")
                    st.write(f"Price: ₹{previous_analysis['current_price']:.2f}")
                    st.write(f"Rating: {previous_analysis['final_recommendation']['overall_rating'].upper()}")
                    st.write(f"Sentiment: {previous_analysis['sentiment_analysis']['overall_sentiment'].title()}")
                    st.write(f"Technical: {previous_analysis['technical_analysis']['technical_sentiment'].title()}")
                    st.write(f"Confidence: {previous_analysis['final_recommendation']['confidence_score']:.2f}")
                
                # Changes summary
                st.subheader("🔄 Summary of Changes")
                
                changes = []
                if comparison['rating_change']:
                    changes.append(f"📊 Rating changed from {previous_analysis['final_recommendation']['overall_rating'].upper()} to {current_analysis['final_recommendation']['overall_rating'].upper()}")
                
                if comparison['technical_change']:
                    changes.append(f"📈 Technical sentiment changed from {previous_analysis['technical_analysis']['technical_sentiment'].title()} to {current_analysis['technical_analysis']['technical_sentiment'].title()}")
                
                if abs(comparison['price_change_pct']) > 5:
                    changes.append(f"💰 Significant price change: {comparison['price_change_pct']:.2f}%")
                
                if abs(comparison['sentiment_change']) > 0.1:
                    changes.append(f"😊 Sentiment changed by {comparison['sentiment_change']:.3f}")
                
                if abs(comparison['confidence_change']) > 0.1:
                    changes.append(f"🎯 Confidence changed by {comparison['confidence_change']:.3f}")
                
                if changes:
                    for change in changes:
                        st.info(change)
                else:
                    st.info("No significant changes detected in this period.")
                
                # Show time series chart of key metrics
                st.subheader("📈 Historical Trend")
                
                # Get more history for trend visualization
                extended_history = get_analysis_history(selected_symbol, days=30)
                if len(extended_history) > 2:
                    trend_df = pd.DataFrame(extended_history)
                    trend_df['analysis_date'] = pd.to_datetime(trend_df['analysis_date'])
                    trend_df = trend_df.sort_values('analysis_date')
                    
                    # Create trend chart
                    fig_trend = go.Figure()
                    
                    fig_trend.add_trace(go.Scatter(
                        x=trend_df['analysis_date'],
                        y=trend_df['current_price'],
                        mode='lines+markers',
                        name='Price',
                        line=dict(color='blue')
                    ))
                    
                    fig_trend.add_trace(go.Scatter(
                        x=trend_df['analysis_date'],
                        y=trend_df['sentiment_score'] * 1000,  # Scale for visibility
                        mode='lines+markers',
                        name='Sentiment (scaled)',
                        line=dict(color='green'),
                        yaxis='y2'
                    ))
                    
                    fig_trend.update_layout(
                        title=f'Price and Sentiment Trend for {selected_symbol}',
                        xaxis_title='Date',
                        yaxis_title='Price (₹)',
                        yaxis2=dict(title='Sentiment Score (scaled)', overlaying='y', side='right'),
                        hovermode='x unified'
                    )
                    
                    st.plotly_chart(fig_trend, use_container_width=True)
                
            else:
                st.warning(f"Not enough analysis history for {selected_symbol}. Need at least 2 analyses for comparison.")
                if selected_symbol not in available_symbols:
                    st.info("💡 Tip: Run an analysis for this stock first to create history!")
        else:
            st.warning("Please select a stock symbol or enter a custom one.")

def portfolio_analysis():
    st.header("📋 Portfolio Analysis")
    
    # Get popular stocks
    try:
        response = requests.get(f"{API_BASE_URL}/popular-stocks")
        if response.status_code == 200:
            popular_stocks = response.json()
            stock_options = [f"{stock['symbol']} - {stock['name']}" for stock in popular_stocks]
        else:
            stock_options = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS"]
    except:
        stock_options = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS"]
    
    selected_stocks = st.multiselect(
        "Select stocks for portfolio analysis",
        stock_options,
        default=stock_options[:3]
    )
    
    if st.button("Analyze Portfolio", type="primary"):
        if selected_stocks:
            # Extract symbols
            symbols = [stock.split(" - ")[0] for stock in selected_stocks]
            
            with st.spinner("Analyzing portfolio... This may take several minutes."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/analyze-portfolio",
                        json={"stock_symbols": symbols}
                    )
                    
                    if response.status_code == 200:
                        portfolio_data = response.json()
                        display_portfolio_analysis(portfolio_data)
                    else:
                        st.error(f"Error: {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to API. Make sure the FastAPI server is running on port 8000.")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

def display_portfolio_analysis(portfolio_data):
    """Display portfolio analysis results"""
    
    st.subheader("📊 Portfolio Summary")
    
    summary = portfolio_data['portfolio_summary']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Stocks", summary['total_stocks_analyzed'])
    
    with col2:
        st.metric("Buy Recommendations", summary['buy_recommendations'])
    
    with col3:
        st.metric("Overall Market Sentiment", summary['overall_market_sentiment'].title())
    
    # Individual stock analysis
    st.subheader("📈 Individual Stock Analysis")
    
    for symbol, analysis in portfolio_data['individual_analysis'].items():
        with st.expander(f"{symbol} - {analysis['final_recommendation']['overall_rating'].upper()}"):
            display_stock_analysis(analysis)

if __name__ == "__main__":
    main()
