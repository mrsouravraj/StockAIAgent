import schedule
import time
import sys
import os
from datetime import datetime
import logging

# Add the project root to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from ai_engine.stock_ai_agent import StockAIAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stock_analysis.log'),
        logging.StreamHandler()
    ]
)

class StockAnalysisScheduler:
    def __init__(self):
        self.ai_agent = StockAIAgent()
        self.watchlist = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS',
            'HINDUNILVR.NS', 'ICICIBANK.NS', 'SBIN.NS', 'ITC.NS'
        ]
    
    def daily_analysis(self):
        """Run daily analysis for watchlist stocks"""
        logging.info("Starting daily analysis...")
        
        for symbol in self.watchlist:
            try:
                logging.info(f"Analyzing {symbol}...")
                analysis = self.ai_agent.analyze_stock(symbol, days_lookback=3)
                
                # You could add email notifications here
                # self.send_alert_if_needed(analysis)
                
                logging.info(f"Completed analysis for {symbol}")
                
            except Exception as e:
                logging.error(f"Error analyzing {symbol}: {str(e)}")
        
        logging.info("Daily analysis completed")
    
    def weekly_deep_analysis(self):
        """Run comprehensive weekly analysis"""
        logging.info("Starting weekly deep analysis...")
        
        try:
            portfolio_analysis = self.ai_agent.analyze_portfolio(self.watchlist)
            logging.info("Weekly portfolio analysis completed")
            
        except Exception as e:
            logging.error(f"Error in weekly analysis: {str(e)}")
    
    def start_scheduler(self):
        """Start the automated scheduler"""
        logging.info("Starting stock analysis scheduler...")
        
        # Schedule daily analysis at 10 AM
        schedule.every().day.at("10:00").do(self.daily_analysis)
        
        # Schedule weekly analysis on Sunday at 9 AM
        schedule.every().sunday.at("09:00").do(self.weekly_deep_analysis)
        
        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

if __name__ == "__main__":
    scheduler = StockAnalysisScheduler()
    scheduler.start_scheduler()
