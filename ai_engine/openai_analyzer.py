
from openai import OpenAI
import json
from typing import Dict, List
import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

class OpenAIStockAnalyzer:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
    def analyze_stock_sentiment(self, news_articles: List[Dict], stock_symbol: str) -> Dict:
        """Analyze sentiment of news articles for a specific stock"""
        
        # Check if we have any news articles
        if not news_articles:
            return {
                "overall_sentiment": "neutral",
                "sentiment_score": 0.5,
                "key_factors": ["No news data available"],
                "short_term_outlook": "neutral",
                "mid_term_outlook": "neutral", 
                "long_term_outlook": "neutral",
                "confidence_level": 0.0,
                "summary": f"No recent news articles found for {stock_symbol}. Sentiment analysis is based on technical indicators only. Consider this analysis with lower confidence."
            }
        
        # Prepare news text for analysis
        news_text = "\n".join([f"Title: {article.get('title', '')}\nContent: {article.get('text', '')[:500]}" 
                              for article in news_articles[:10]])  # Limit to avoid token limits
        
        prompt = f"""
        As a financial analyst, analyze the sentiment of the following news articles about {stock_symbol}:
        
        {news_text}
        
        Provide analysis in the following JSON format:
        {{
            "overall_sentiment": "positive/negative/neutral",
            "sentiment_score": 0.0 to 1.0,
            "key_factors": ["factor1", "factor2", "factor3"],
            "short_term_outlook": "bullish/bearish/neutral",
            "mid_term_outlook": "bullish/bearish/neutral", 
            "long_term_outlook": "bullish/bearish/neutral",
            "confidence_level": 0.0 to 1.0,
            "summary": "Brief summary of key findings"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an experienced financial analyst specializing in Indian stock markets. Always respond with valid JSON format only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            response_content = response.choices[0].message.content.strip()
            print(f"AI Response (sentiment): {response_content[:200]}...")  # Debug print
            
            if not response_content:
                return {"error": "Empty response from AI"}
            
            # Extract JSON from markdown code blocks if present
            if response_content.startswith('```json'):
                response_content = response_content.replace('```json', '').replace('```', '').strip()
            elif response_content.startswith('```'):
                response_content = response_content.replace('```', '').strip()
                
            result = json.loads(response_content)
            return result
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error in sentiment analysis: {e}")
            print(f"Raw response: {response.choices[0].message.content}")
            return {"error": f"Invalid JSON response: {str(e)}"}
        except Exception as e:
            print(f"Error in sentiment analysis: {e}")
            return {"error": str(e)}
    
    def analyze_technical_indicators(self, stock_data: pd.DataFrame, stock_symbol: str) -> Dict:
        """Analyze technical indicators using AI"""
        
        # Calculate basic technical indicators
        stock_data['SMA_20'] = stock_data['Close'].rolling(window=20).mean()
        stock_data['SMA_50'] = stock_data['Close'].rolling(window=50).mean()
        stock_data['RSI'] = self.calculate_rsi(stock_data['Close'])
        
        # Prepare data summary for AI analysis
        recent_data = stock_data.tail(10).to_string()
        current_price = stock_data['Close'].iloc[-1]
        sma_20 = stock_data['SMA_20'].iloc[-1]
        sma_50 = stock_data['SMA_50'].iloc[-1]
        rsi = stock_data['RSI'].iloc[-1]
        
        prompt = f"""
        Analyze the technical indicators for {stock_symbol}:
        
        Current Price: {current_price}
        20-day SMA: {sma_20}
        50-day SMA: {sma_50}
        RSI: {rsi}
        
        Recent price data:
        {recent_data}
        
        Provide technical analysis in JSON format:
        {{
            "technical_sentiment": "bullish/bearish/neutral",
            "support_levels": [price1, price2],
            "resistance_levels": [price1, price2],
            "short_term_signal": "buy/sell/hold",
            "mid_term_signal": "buy/sell/hold",
            "long_term_signal": "buy/sell/hold",
            "risk_level": "low/medium/high",
            "key_observations": ["observation1", "observation2"],
            "target_price_range": {{"min": 0, "max": 0}}
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a technical analysis expert for Indian stock markets. Always respond with valid JSON format only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            
            response_content = response.choices[0].message.content.strip()
            print(f"AI Response (technical): {response_content[:200]}...")  # Debug print
            
            if not response_content:
                return {"error": "Empty response from AI"}
            
            # Extract JSON from markdown code blocks if present
            if response_content.startswith('```json'):
                response_content = response_content.replace('```json', '').replace('```', '').strip()
            elif response_content.startswith('```'):
                response_content = response_content.replace('```', '').strip()
                
            result = json.loads(response_content)
            return result
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error in technical analysis: {e}")
            print(f"Raw response: {response.choices[0].message.content}")
            return {"error": f"Invalid JSON response: {str(e)}"}
        except Exception as e:
            print(f"Error in technical analysis: {e}")
            return {"error": str(e)}
    
    def generate_investment_recommendation(self, sentiment_analysis: Dict, technical_analysis: Dict, 
                                         stock_symbol: str, current_price: float) -> Dict:
        """Generate final investment recommendation"""
        
        prompt = f"""
        Based on the following analysis for {stock_symbol} (Current Price: {current_price}):
        
        Sentiment Analysis: {json.dumps(sentiment_analysis, indent=2)}
        Technical Analysis: {json.dumps(technical_analysis, indent=2)}
        
        Provide a comprehensive investment recommendation in JSON format:
        {{
            "overall_rating": "strong_buy/buy/hold/sell/strong_sell",
            "confidence_score": 0.0 to 1.0,
            "time_horizon_recommendations": {{
                "short_term": {{"action": "buy/sell/hold", "time_frame": "1-3 months", "expected_return": "percentage"}},
                "mid_term": {{"action": "buy/sell/hold", "time_frame": "3-12 months", "expected_return": "percentage"}},
                "long_term": {{"action": "buy/sell/hold", "time_frame": "1-3 years", "expected_return": "percentage"}}
            }},
            "risk_assessment": "low/medium/high",
            "key_reasons": ["reason1", "reason2", "reason3"],
            "price_targets": {{"conservative": 0, "optimistic": 0}},
            "stop_loss": 0,
            "portfolio_allocation": "percentage of portfolio to allocate",
            "disclaimer": "Important risk considerations"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a senior investment advisor providing recommendations for Indian stock markets. Always respond with valid JSON format only and include appropriate risk disclaimers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            response_content = response.choices[0].message.content.strip()
            print(f"AI Response (recommendation): {response_content[:200]}...")  # Debug print
            
            if not response_content:
                return {"error": "Empty response from AI"}
            
            # Extract JSON from markdown code blocks if present
            if response_content.startswith('```json'):
                response_content = response_content.replace('```json', '').replace('```', '').strip()
            elif response_content.startswith('```'):
                response_content = response_content.replace('```', '').strip()
                
            result = json.loads(response_content)
            return result
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error in recommendation: {e}")
            print(f"Raw response: {response.choices[0].message.content}")
            return {"error": f"Invalid JSON response: {str(e)}"}
        except Exception as e:
            print(f"Error generating recommendation: {e}")
            return {"error": str(e)}
    
    def calculate_rsi(self, prices, window=14):
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
