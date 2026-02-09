#!/usr/bin/env python
"""
Script to verify the uploaded data in Aurora DSQL
"""
import os
import django
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from api.models import StockTechnicalData

def verify_data():
    """Verify the uploaded stock data."""
    
    # Query using Aurora database
    stocks = StockTechnicalData.objects.using('aurora').all()[:10]
    
    print("=" * 80)
    print(f"Total Records in Aurora DSQL: {StockTechnicalData.objects.using('aurora').count()}")
    print("=" * 80)
    print("\nFirst 10 Records:")
    print("-" * 80)
    
    for stock in stocks:
        print(f"\n📊 {stock.stock_name}")
        print(f"   Close Price: {stock.close_price}")
        print(f"   1D Return: {stock.one_day_return}%")
        print(f"   Buy Recos: {stock.percentage_buy_recos}%")
        print(f"   Momentum Rank: {stock.price_momentum_rank}")
        print(f"   Analysts: {stock.number_of_analysts}")
        print(f"   Created: {stock.created_at}")
    
    print("-" * 80)

if __name__ == '__main__':
    verify_data()
