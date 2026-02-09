#!/usr/bin/env python
"""
Script to update Aurora DSQL table schema to match the expanded Django model
with all 23 CSV fields.
"""
import os
import django
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from django.db import connections

def update_aurora_table():
    """Drop and recreate the table with all fields."""
    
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
        
        -- Metadata
        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    with connections['aurora'].cursor() as cursor:
        print("=" * 80)
        print("Updating Aurora DSQL Table Schema")
        print("=" * 80)
        
        print("\n[1/3] Dropping old table...")
        cursor.execute(drop_sql)
        print("✅ Old table dropped")
        
        print("\n[2/3] Creating new table with all 23 fields...")
        cursor.execute(create_sql)
        print("✅ New table created")
        
        print("\n[3/3] Verifying table schema...")
        cursor.execute("""
            SELECT column_name, data_type, character_maximum_length,
                   numeric_precision, numeric_scale, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'api_stocktechnicaldata'
            ORDER BY ordinal_position;
        """)
        
        rows = cursor.fetchall()
        print(f"\n📋 Table Schema ({len(rows)} columns):")
        print("-" * 80)
        for row in rows:
            col_name, data_type, max_len, num_prec, num_scale, nullable = row
            
            type_info = data_type
            if max_len:
                type_info += f"({max_len})"
            elif num_prec and num_scale is not None:
                type_info += f"({num_prec},{num_scale})"
            
            null_info = "NULL" if nullable == "YES" else "NOT NULL"
            print(f"  {col_name:<35} {type_info:<25} {null_info}")
        print("-" * 80)
        
        print("\n✅ Aurora DSQL table schema updated successfully!")
        print("   Ready to accept CSV uploads with all 23 fields.")

if __name__ == '__main__':
    update_aurora_table()
