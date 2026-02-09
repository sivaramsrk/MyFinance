#!/usr/bin/env python
"""
Script to drop and recreate the api_stocktechnicaldata table in Aurora DSQL
with the correct schema matching the Django model.
"""
import os
import django
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from django.db import connection

def fix_aurora_table():
    """Drop and recreate the api_stocktechnicaldata table with correct schema."""
    
    # SQL to drop the old table
    drop_sql = "DROP TABLE IF EXISTS api_stocktechnicaldata CASCADE;"
    
    # SQL to create the table with correct schema (matching the Django migration)
    create_sql = """
    CREATE TABLE api_stocktechnicaldata (
        id bigserial NOT NULL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        ticker VARCHAR(50) NOT NULL,
        sub_sector VARCHAR(255) NOT NULL,
        market_cap NUMERIC(20, 2) NOT NULL,
        percentage_upside NUMERIC(10, 2),
        percentage_buy_recos NUMERIC(10, 2),
        no_of_analysts_with_buy_reco INTEGER,
        percentage_hold_recos NUMERIC(10, 2),
        total_no_of_analysts INTEGER,
        price_momentum_rank INTEGER,
        weekly_change_in_volume NUMERIC(20, 2),
        weekly_change_in_obv NUMERIC(20, 2),
        fii_holding_change_3m NUMERIC(10, 2),
        dii_holding_change_3m NUMERIC(10, 2),
        close_price NUMERIC(20, 2) NOT NULL,
        daily_return NUMERIC(10, 2),
        weekly_return NUMERIC(10, 2),
        monthly_return NUMERIC(10, 2),
        ema_10d NUMERIC(20, 2),
        ema_50d NUMERIC(20, 2),
        ema_100d NUMERIC(20, 2),
        ema_200d NUMERIC(20, 2),
        rsi_14d NUMERIC(10, 2),
        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    # Use the aurora database connection
    with connection.cursor() as cursor:
        print("Dropping old table...")
        cursor.execute(drop_sql)
        print("✅ Old table dropped")
        
        print("\nCreating new table with correct schema...")
        cursor.execute(create_sql)
        print("✅ New table created")
        
        # Verify the table was created
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'api_stocktechnicaldata'
            ORDER BY ordinal_position;
        """)
        
        print("\n📋 Table Schema:")
        print("-" * 60)
        for row in cursor.fetchall():
            print(f"  {row[0]:<30} {row[1]:<20} NULL: {row[2]}")
        print("-" * 60)

if __name__ == '__main__':
    print("=" * 60)
    print("Fixing Aurora DSQL Table Schema")
    print("=" * 60)
    fix_aurora_table()
    print("\n✅ Table schema fixed successfully!")
