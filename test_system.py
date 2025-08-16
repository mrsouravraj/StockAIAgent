#!/usr/bin/env python3
"""
Test script to verify all StockAI Agent components are working properly
"""

import sys
import os
from datetime import datetime

def test_imports():
    """Test that all modules can be imported successfully"""
    print("Testing imports...")
    
    try:
        from ai_engine.stock_ai_agent import StockAIAgent
        print("✅ StockAIAgent import successful")
    except ImportError as e:
        print(f"❌ StockAIAgent import failed: {e}")
        return False
    
    try:
        from data_collectors.news_scraper import NewsCollector
        print("✅ NewsCollector import successful")
    except ImportError as e:
        print(f"❌ NewsCollector import failed: {e}")
        return False
    
    try:
        from data_collectors.stock_data import IndianStockDataCollector
        print("✅ IndianStockDataCollector import successful")
    except ImportError as e:
        print(f"❌ IndianStockDataCollector import failed: {e}")
        return False
    
    try:
        from automation.scheduler import StockAnalysisScheduler
        print("✅ StockAnalysisScheduler import successful")
    except ImportError as e:
        print(f"❌ StockAnalysisScheduler import failed: {e}")
        return False
    
    return True

def test_stock_data_collection():
    """Test stock data collection"""
    print("\nTesting stock data collection...")
    
    try:
        from data_collectors.stock_data import IndianStockDataCollector
        collector = IndianStockDataCollector()
        data, info = collector.fetch_stock_data('RELIANCE.NS', period='1mo')
        
        if data is not None and not data.empty:
            print(f"✅ Stock data collection successful - {len(data)} records")
            print(f"   Current price: ₹{data['Close'].iloc[-1]:.2f}")
            return True
        else:
            print("❌ Stock data collection failed - no data returned")
            return False
    except Exception as e:
        print(f"❌ Stock data collection failed: {e}")
        return False

def test_news_collection():
    """Test news collection"""
    print("\nTesting news collection...")
    
    try:
        from data_collectors.news_scraper import NewsCollector
        collector = NewsCollector()
        articles = collector.scrape_google_news('RELIANCE.NS stock', days=3)
        
        if articles and len(articles) > 0:
            print(f"✅ News collection successful - {len(articles)} articles found")
            return True
        else:
            print("❌ News collection failed - no articles found")
            return False
    except Exception as e:
        print(f"❌ News collection failed: {e}")
        return False

def test_ai_analysis():
    """Test AI analysis"""
    print("\nTesting AI analysis...")
    
    try:
        from ai_engine.stock_ai_agent import StockAIAgent
        agent = StockAIAgent()
        
        # Test with a quick analysis
        print("Running quick analysis for RELIANCE.NS...")
        analysis = agent.analyze_stock('RELIANCE.NS', days_lookback=1)
        
        if analysis and 'stock_symbol' in analysis:
            print(f"✅ AI analysis successful")
            print(f"   Stock: {analysis['stock_symbol']}")
            print(f"   Current Price: ₹{analysis['current_price']:.2f}")
            print(f"   Sentiment: {analysis['sentiment_analysis']['overall_sentiment']}")
            print(f"   Technical: {analysis['technical_analysis']['technical_sentiment']}")
            print(f"   Recommendation: {analysis['final_recommendation']['overall_rating']}")
            return True
        else:
            print("❌ AI analysis failed - invalid response")
            return False
    except Exception as e:
        print(f"❌ AI analysis failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 StockAI Agent System Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_stock_data_collection,
        test_news_collection,
        test_ai_analysis
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
