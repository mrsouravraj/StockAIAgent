import yfinance as yf
import requests
import pandas as pd
from datetime import datetime, timedelta

class IndianStockDataCollector:
    def __init__(self):
        self.nse_symbols = self.get_nse_symbols()
    
    def get_nse_symbols(self):
        """Get Indian stock symbols (NSE format)"""
        # Common Indian stocks with .NS suffix for yfinance
        symbols = ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 
                  'HINDUNILVR.NS', 'ICICIBANK.NS', 'SBIN.NS', 'ITC.NS']
        return symbols
    
    def fetch_stock_data(self, symbol, period='1y'):
        """Fetch historical stock data"""
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            info = stock.info
            return data, info
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None, None
    
    def get_real_time_data(self, symbols):
        """Get current stock prices"""
        data = {}
        for symbol in symbols:
            try:
                stock = yf.Ticker(symbol)
                current_data = stock.history(period='1d', interval='1m').tail(1)
                data[symbol] = current_data
            except Exception as e:
                print(f"Error getting real-time data for {symbol}: {e}")
        return data
