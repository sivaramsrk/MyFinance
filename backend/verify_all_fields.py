#!/usr/bin/env python
"""
Script to verify all fields are correctly populated in Aurora DSQL
"""
import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from api.models import StockTechnicalData

def verify_all_fields():
    """Verify all fields are populated correctly."""
    
    stock = StockTechnicalData.objects.using('aurora').first()
    
    if not stock:
        print("❌ No records found!")
        return
    
    print("=" * 80)
    print(f"Sample Record: {stock.name}")
    print("=" * 80)
    
    # Basic info
    print(f"\n📊 Basic Information:")
    print(f"   Name: {stock.name}")
    print(f"   Ticker: {stock.ticker}")
    print(f"   Sub-Sector: {stock.sub_sector}")
    print(f"   Market Cap: {stock.market_cap}")
    
    # Analyst recommendations
    print(f"\n📈 Analyst Recommendations:")
    print(f"   Percentage Upside: {stock.percentage_upside}%")
    print(f"   Percentage Buy Recos: {stock.percentage_buy_recos}%")
    print(f"   No. of Analysts with Buy Reco: {stock.no_of_analysts_with_buy_reco}")
    print(f"   Percentage Hold Recos: {stock.percentage_hold_recos}%")
    print(f"   Total No. of Analysts: {stock.total_no_of_analysts}")
    print(f"   Price Momentum Rank: {stock.price_momentum_rank}")
    
    # Volume and holdings
    print(f"\n📊 Volume & Holdings Changes:")
    print(f"   1W Change in Volume: {stock.weekly_change_in_volume}%")
    print(f"   1W Change in OBV: {stock.weekly_change_in_obv}%")
    print(f"   FII Holding Change (3M): {stock.fii_holding_change_3m}%")
    print(f"   DII Holding Change (3M): {stock.dii_holding_change_3m}%")
    
    # Price and returns
    print(f"\n💰 Price & Returns:")
    print(f"   Close Price: {stock.close_price}")
    print(f"   1D Return: {stock.daily_return}%")
    print(f"   1W Return: {stock.weekly_return}%")
    print(f"   1M Return: {stock.monthly_return}%")
    
    # Technical indicators
    print(f"\n📉 Technical Indicators:")
    print(f"   10D EMA: {stock.ema_10d}")
    print(f"   50D EMA: {stock.ema_50d}")
    print(f"   100D EMA: {stock.ema_100d}")
    print(f"   200D EMA: {stock.ema_200d}")
    print(f"   RSI (14D): {stock.rsi_14d}")
    
    print(f"\n⏰ Created At: {stock.created_at}")
    print("=" * 80)
    
    # Count total records
    total = StockTechnicalData.objects.using('aurora').count()
    print(f"\n✅ Total Records in Aurora DSQL: {total}")

if __name__ == '__main__':
    verify_all_fields()
