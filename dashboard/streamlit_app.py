import streamlit as st
import requests
import json
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configure Streamlit page
st.set_page_config(
    page_title="Stock AI Agent Dashboard",
    page_icon="📈",
    layout="wide"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

def main():
    st.title("🤖 Stock AI Agent Dashboard")
    st.markdown("AI-powered stock analysis for Indian markets")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", ["Single Stock Analysis", "Portfolio Analysis", "Stock History"])
    
    if page == "Single Stock Analysis":
        single_stock_analysis()
    elif page == "Portfolio Analysis":
        portfolio_analysis()
    elif page == "Stock History":
        stock_history()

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
                        display_stock_analysis(analysis)
                    else:
                        st.error(f"Error: {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to API. Make sure the FastAPI server is running on port 8000.")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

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

def stock_history():
    st.header("📅 Stock Analysis History")
    
    stock_symbol = st.text_input("Enter Stock Symbol", value="RELIANCE.NS")
    days = st.selectbox("History Period (days)", [7, 30, 60, 90], index=1)
    
    if st.button("Get History"):
        try:
            response = requests.get(f"{API_BASE_URL}/stock-history/{stock_symbol}?days={days}")
            
            if response.status_code == 200:
                history_data = response.json()
                st.write(f"Historical analysis for {history_data['stock_symbol']}")
                
                if history_data['history']:
                    # Display history as a table
                    df = pd.DataFrame(history_data['history'])
                    st.dataframe(df)
                else:
                    st.info("No historical data found for this stock.")
            else:
                st.error(f"Error: {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to API. Make sure the FastAPI server is running on port 8000.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
