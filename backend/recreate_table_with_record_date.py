#!/usr/bin/env python
"""
Script to recreate Aurora DSQL table with record_date column
"""
import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from django.db import connections

def recreate_table_with_record_date():
    """Drop and recreate table with record_date column."""
    
    drop_sql = "DROP TABLE IF EXISTS api_stocktechnicaldata CASCADE;"
    
    create_sql = """
    CREATE TABLE api_stocktechnicaldata (
        id uuid NOT NULL PRIMARY KEY DEFAULT gen_random_uuid(),
        
        -- Basic stock information
        name VARCHAR(255) NOT NULL,
        ticker VARCHAR(50) NOT NULL,
        sub_sector VARCHAR(255) NOT NULL,
        market_cap NUMERIC(20, 2) NOT NULL,
        
        -- Analyst recommendations
        percentage_upside NUMERIC(10, 2),
        percentage_buy_recos NUMERIC(10, 2),
        no_of_analysts_with_buy_reco INTEGER,
        percentage_hold_recos NUMERIC(10, 2),
        total_no_of_analysts INTEGER,
        price_momentum_rank INTEGER,
        
        -- Volume and holdings changes
        weekly_change_in_volume NUMERIC(20, 2),
        weekly_change_in_obv NUMERIC(20, 2),
        fii_holding_change_3m NUMERIC(10, 2),
        dii_holding_change_3m NUMERIC(10, 2),
        
        -- Price and returns
        close_price NUMERIC(20, 2) NOT NULL,
        daily_return NUMERIC(10, 2),
        weekly_return NUMERIC(10, 2),
        monthly_return NUMERIC(10, 2),
        
        -- Technical indicators - EMAs
        ema_10d NUMERIC(20, 2),
        ema_50d NUMERIC(20, 2),
        ema_100d NUMERIC(20, 2),
        ema_200d NUMERIC(20, 2),
        
        -- Technical indicators - RSI
        rsi_14d NUMERIC(10, 2),
        
        -- Record date (NEW FIELD)
        record_date DATE NOT NULL,
        
        -- Metadata
        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
        
        -- Unique constraint to prevent duplicate data for same date
        UNIQUE(record_date, ticker)
    );
    """
    
    with connections['aurora'].cursor() as cursor:
        print("=" * 80)
        print("Recreating Aurora DSQL Table with record_date Column")
        print("=" * 80)
        
        print("\n[1/3] Dropping existing table...")
        cursor.execute(drop_sql)
        print("✅ Table dropped")
        
        print("\n[2/3] Creating new table with record_date column...")
        cursor.execute(create_sql)
        print("✅ Table created with record_date (NOT NULL)")
        print("   Added UNIQUE constraint on (record_date, ticker)")
        
        print("\n[3/3] Verifying table schema...")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'api_stocktechnicaldata'
            ORDER BY ordinal_position;
        """)
        
        rows = cursor.fetchall()
        print(f"\n📋 Table Schema ({len(rows)} columns):")
        print("-" * 80)
        for row in rows:
            col_name, data_type, nullable = row
            null_info = "NULL" if nullable == "YES" else "NOT NULL"
            marker = "🆕" if col_name == "record_date" else "  "
            print(f"{marker} {col_name:<35} {data_type:<25} {null_info}")
        print("-" * 80)
        
        print("\n✅ Table recreated successfully with record_date column!")
        print("   UNIQUE constraint ensures no duplicate ticker data for same date")

if __name__ == '__main__':
    recreate_table_with_record_date()
