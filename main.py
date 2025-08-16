#!/usr/bin/env python3
"""
Stock AI Agent - Main Entry Point
Run comprehensive stock analysis using AI
"""

import argparse
import sys
from ai_engine.stock_ai_agent import StockAIAgent
import json

def main():
    parser = argparse.ArgumentParser(description='Stock AI Agent')
    parser.add_argument('--stock', '-s', help='Stock symbol to analyze (e.g., RELIANCE.NS)')
    parser.add_argument('--portfolio', '-p', nargs='+', help='Multiple stocks for portfolio analysis')
    parser.add_argument('--days', '-d', type=int, default=7, help='Days of news to analyze')
    parser.add_argument('--output', '-o', help='Output file for results (JSON format)')
    
    args = parser.parse_args()
    
    # Initialize AI Agent
    ai_agent = StockAIAgent()
    
    if args.stock:
        # Single stock analysis
        print(f"Analyzing {args.stock}...")
        result = ai_agent.analyze_stock(args.stock, args.days)
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"Results saved to {args.output}")
        else:
            print(json.dumps(result, indent=2))
    
    elif args.portfolio:
        # Portfolio analysis
        print(f"Analyzing portfolio: {', '.join(args.portfolio)}")
        result = ai_agent.analyze_portfolio(args.portfolio)
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"Results saved to {args.output}")
        else:
            print(json.dumps(result, indent=2))
    
    else:
        print("Please specify either --stock or --portfolio")
        parser.print_help()

if __name__ == "__main__":
    main()
