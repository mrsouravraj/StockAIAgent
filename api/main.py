from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json

from ai_engine.stock_ai_agent import StockAIAgent

app = FastAPI(title="Stock AI Agent API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI Agent
ai_agent = StockAIAgent()

class StockAnalysisRequest(BaseModel):
    stock_symbol: str
    days_lookback: Optional[int] = 7

class PortfolioAnalysisRequest(BaseModel):
    stock_symbols: List[str]

@app.get("/")
async def root():
    return {"message": "Stock AI Agent API is running"}

@app.post("/analyze-stock")
async def analyze_stock(request: StockAnalysisRequest, background_tasks: BackgroundTasks):
    """Analyze a single stock"""
    try:
        # Run analysis in background if it takes too long
        result = ai_agent.analyze_stock(request.stock_symbol, request.days_lookback)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-portfolio")
async def analyze_portfolio(request: PortfolioAnalysisRequest):
    """Analyze a portfolio of stocks"""
    try:
        result = ai_agent.analyze_portfolio(request.stock_symbols)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stock-history/{stock_symbol}")
async def get_stock_history(stock_symbol: str, days: int = 30):
    """Get historical analysis for a stock"""
    try:
        history = ai_agent.get_historical_analysis(stock_symbol, days)
        return {"stock_symbol": stock_symbol, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/popular-stocks")
async def get_popular_stocks():
    """Get list of popular Indian stocks"""
    popular_stocks = [
        {"symbol": "RELIANCE.NS", "name": "Reliance Industries"},
        {"symbol": "TCS.NS", "name": "Tata Consultancy Services"},
        {"symbol": "HDFCBANK.NS", "name": "HDFC Bank"},
        {"symbol": "INFY.NS", "name": "Infosys"},
        {"symbol": "HINDUNILVR.NS", "name": "Hindustan Unilever"},
        {"symbol": "ICICIBANK.NS", "name": "ICICI Bank"},
        {"symbol": "SBIN.NS", "name": "State Bank of India"},
        {"symbol": "ITC.NS", "name": "ITC Limited"}
    ]
    return popular_stocks

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
