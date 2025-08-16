import pandas as pd
from datetime import datetime, timedelta
import json
import sqlite3
from typing import Dict, List

from data_collectors.stock_data import IndianStockDataCollector
from data_collectors.news_scraper import NewsCollector
from ai_engine.openai_analyzer import OpenAIStockAnalyzer

class StockAIAgent:
    def __init__(self, db_path='stock_analysis.db'):
        self.stock_collector = IndianStockDataCollector()
        self.news_collector = NewsCollector()
        self.ai_analyzer = OpenAIStockAnalyzer()
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for storing analysis results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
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
        
        conn.commit()
        conn.close()
    
    def analyze_stock(self, stock_symbol: str, days_lookback: int = 7) -> Dict:
        """Main method to analyze a stock comprehensively"""
        
        print(f"Starting comprehensive analysis for {stock_symbol}...")
        
        # Step 1: Collect stock data
        print("Collecting stock data...")
        stock_data, stock_info = self.stock_collector.fetch_stock_data(stock_symbol, period='1y')
        
        if stock_data is None:
            return {"error": f"Unable to fetch stock data for {stock_symbol}"}
        
        current_price = stock_data['Close'].iloc[-1]
        
        # Step 2: Collect news articles
        print("Collecting news articles...")
        company_name = stock_info.get('longName', stock_symbol.replace('.NS', ''))
        news_articles = self.news_collector.scrape_google_news(f"{company_name} stock", days=days_lookback)
        
        print(f"Found {len(news_articles)} news articles")
        
        # Get full article content for sentiment analysis
        detailed_articles = []
        for article in news_articles[:5]:  # Limit to 5 articles to avoid API limits
            content = self.news_collector.extract_article_content(article['link'])
            if content:
                detailed_articles.append(content)
        
        print(f"Successfully extracted content from {len(detailed_articles)} articles")
        
        # If no articles found, be transparent about it
        if not detailed_articles:
            print("WARNING: No real news articles found for sentiment analysis. Analysis will be based on technical indicators only.")
            # Don't create fake news - just note that sentiment analysis will be limited
            detailed_articles = []
        
        # Step 3: AI Analysis
        print("Performing AI sentiment analysis...")
        sentiment_analysis = self.ai_analyzer.analyze_stock_sentiment(detailed_articles, stock_symbol)
        
        print("Performing technical analysis...")
        technical_analysis = self.ai_analyzer.analyze_technical_indicators(stock_data, stock_symbol)
        
        print("Generating investment recommendation...")
        final_recommendation = self.ai_analyzer.generate_investment_recommendation(
            sentiment_analysis, technical_analysis, stock_symbol, current_price
        )
        
        # Step 4: Compile comprehensive report
        comprehensive_report = {
            'stock_symbol': stock_symbol,
            'company_name': company_name,
            'analysis_date': datetime.now().isoformat(),
            'current_price': current_price,
            'sentiment_analysis': sentiment_analysis,
            'technical_analysis': technical_analysis,
            'final_recommendation': final_recommendation,
            'news_articles_analyzed': len(detailed_articles),
            'data_period': '1 year historical data'
        }
        
        # Step 5: Store results in database
        self.save_analysis_to_db(comprehensive_report)
        
        print(f"Analysis completed for {stock_symbol}")
        return comprehensive_report
    
    def save_analysis_to_db(self, analysis_result: Dict):
        """Save analysis results to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO stock_analysis 
            (stock_symbol, analysis_date, sentiment_analysis, technical_analysis, 
             final_recommendation, current_price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            analysis_result['stock_symbol'],
            analysis_result['analysis_date'],
            json.dumps(analysis_result['sentiment_analysis']),
            json.dumps(analysis_result['technical_analysis']),
            json.dumps(analysis_result['final_recommendation']),
            analysis_result['current_price']
        ))
        
        conn.commit()
        conn.close()
    
    def get_historical_analysis(self, stock_symbol: str, days: int = 30) -> List[Dict]:
        """Retrieve historical analysis for a stock"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM stock_analysis 
            WHERE stock_symbol = ? AND analysis_date > datetime('now', '-{} days')
            ORDER BY analysis_date DESC
        '''.format(days), (stock_symbol,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def analyze_portfolio(self, stock_symbols: List[str]) -> Dict:
        """Analyze multiple stocks as a portfolio"""
        portfolio_analysis = {}
        
        for symbol in stock_symbols:
            print(f"Analyzing {symbol}...")
            analysis = self.analyze_stock(symbol)
            portfolio_analysis[symbol] = analysis
        
        # Generate portfolio-level recommendations
        portfolio_summary = self.generate_portfolio_summary(portfolio_analysis)
        
        return {
            'individual_analysis': portfolio_analysis,
            'portfolio_summary': portfolio_summary,
            'analysis_date': datetime.now().isoformat()
        }
    
    def generate_portfolio_summary(self, portfolio_analysis: Dict) -> Dict:
        """Generate summary for entire portfolio"""
        # This would use AI to analyze the entire portfolio
        # For brevity, returning a simple summary
        
        total_stocks = len(portfolio_analysis)
        buy_signals = sum(1 for analysis in portfolio_analysis.values() 
                         if analysis.get('final_recommendation', {}).get('overall_rating') in ['buy', 'strong_buy'])
        
        return {
            'total_stocks_analyzed': total_stocks,
            'buy_recommendations': buy_signals,
            'hold_recommendations': total_stocks - buy_signals,
            'overall_market_sentiment': 'bullish' if buy_signals > total_stocks/2 else 'bearish'
        }
