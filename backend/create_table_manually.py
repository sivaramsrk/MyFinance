#!/usr/bin/env python
"""
Manually create the Aurora DSQL table with correct schema.
This bypasses Django migrations which fail due to IDENTITY constraint limitations.
"""

import os
import sys
import django
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from django.db import connections

def create_table_manually():
    """Create the table manually with correct schema."""
    
    # SQL to create the table matching the current model
    create_table_sql = """
        CREATE TABLE IF NOT EXISTS stock_schema.api_stocktechnicaldata (
            id UUID NOT NULL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            ticker VARCHAR(50) NOT NULL,
            sub_sector VARCHAR(255) NOT NULL,
            market_cap DECIMAL(20, 2) NOT NULL,
            percentage_upside DECIMAL(10, 2) NULL,
            percentage_buy_recos DECIMAL(10, 2) NULL,
            no_of_analysts_with_buy_reco INTEGER NULL,
            percentage_hold_recos DECIMAL(10, 2) NULL,
            total_no_of_analysts INTEGER NULL,
            price_momentum_rank INTEGER NULL,
            weekly_change_in_volume DECIMAL(20, 2) NULL,
            weekly_change_in_obv DECIMAL(20, 2) NULL,
            fii_holding_change_3m DECIMAL(10, 2) NULL,
            dii_holding_change_3m DECIMAL(10, 2) NULL,
            close_price DECIMAL(20, 2) NOT NULL,
            daily_return DECIMAL(10, 2) NULL,
            weekly_return DECIMAL(10, 2) NULL,
            monthly_return DECIMAL(10, 2) NULL,
            ema_10d DECIMAL(20, 2) NULL,
            ema_50d DECIMAL(20, 2) NULL,
            ema_100d DECIMAL(20, 2) NULL,
            ema_200d DECIMAL(20, 2) NULL,
            rsi_14d DECIMAL(10, 2) NULL,
            macd_line_1 DECIMAL(20, 10) NULL,
            macd_line_2 DECIMAL(20, 10) NULL,
            adx_rating DECIMAL(10, 2) NULL,
            record_date DATE NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (record_date, ticker)
        );
    """
    
    # SQL to mark migrations as applied
    mark_migrations_sql = [
        """
        INSERT INTO stock_schema.django_migrations (app, name, applied)
        VALUES ('api', '0001_initial', NOW())
        ON CONFLICT DO NOTHING;
        """,
        """
        INSERT INTO stock_schema.django_migrations (app, name, applied)
        VALUES ('api', '0002_stocktechnicaldata_record_date_and_more', NOW())
        ON CONFLICT DO NOTHING;
        """,
        """
        INSERT INTO stock_schema.django_migrations (app, name, applied)
        VALUES ('api', '0003_stocktechnicaldata_adx_rating_and_more', NOW())
        ON CONFLICT DO NOTHING;
        """,
        """
        INSERT INTO stock_schema.django_migrations (app, name, applied)
        VALUES ('api', '0004_alter_stocktechnicaldata_adx_rating', NOW())
        ON CONFLICT DO NOTHING;
        """
    ]
    
    try:
        with connections['aurora'].cursor() as cursor:
            print("Connected to Aurora DSQL database")
            
            # Create the table
            print("\nCreating table...")
            cursor.execute(create_table_sql)
            print("✓ Table created successfully")
            
            # Mark migrations as applied
            print("\nMarking migrations as applied...")
            for i, sql in enumerate(mark_migrations_sql, 1):
                cursor.execute(sql)
                print(f"✓ Migration {i} marked as applied")
            
            # Verify the table schema
            print("\n" + "="*60)
            print("Verifying table schema...")
            print("="*60)
            cursor.execute("""
                SELECT column_name, data_type, numeric_precision, numeric_scale
                FROM information_schema.columns
                WHERE table_schema = 'stock_schema' 
                  AND table_name = 'api_stocktechnicaldata'
                  AND column_name IN ('macd_line_1', 'macd_line_2', 'adx_rating')
                ORDER BY column_name;
            """)
            results = cursor.fetchall()
            
            if results:
                print("\nKey column definitions:")
                print(f"{'Column Name':<20} {'Data Type':<15} {'Precision':<10} {'Scale':<10}")
                print("-" * 60)
                for row in results:
                    print(f"{row[0]:<20} {row[1]:<15} {str(row[2]):<10} {str(row[3]):<10}")
                
                # Verify adx_rating
                adx_row = [r for r in results if r[0] == 'adx_rating'][0]
                if adx_row[2] == 10 and adx_row[3] == 2:
                    print("\n✓ ADX rating column has correct precision (10, 2)")
                    return True
                else:
                    print(f"\n⚠ Warning: ADX rating has precision ({adx_row[2]}, {adx_row[3]})")
                    return False
            else:
                print("\n⚠ Warning: Columns not found")
                return False
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("="*60)
    print("Creating Aurora DSQL Table Manually")
    print("="*60)
    
    success = create_table_manually()
    
    if success:
        print("\n" + "="*60)
        print("✓ SUCCESS: Table created with correct schema!")
        print("="*60)
        print("\nYou can now upload your CSV data.")
        print("The adx_rating field will accept values from 0 to 99999999.99")
    else:
        print("\n" + "="*60)
        print("✗ FAILED: Operation failed. Please check the errors above.")
        print("="*60)
        sys.exit(1)
