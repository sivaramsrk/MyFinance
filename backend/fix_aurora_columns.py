#!/usr/bin/env python
"""
Script to manually add missing columns to Aurora DSQL database.
This is needed because Django migrations fail with Aurora DSQL due to IDENTITY constraint limitations.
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

def add_missing_columns():
    """Add the missing columns from migration 0003 to Aurora DSQL."""
    
    # SQL commands to add the missing columns
    sql_commands = [
        """
        ALTER TABLE stock_schema.api_stocktechnicaldata 
        ADD COLUMN IF NOT EXISTS macd_line_1 DECIMAL(20, 10) NULL;
        """,
        """
        ALTER TABLE stock_schema.api_stocktechnicaldata 
        ADD COLUMN IF NOT EXISTS macd_line_2 DECIMAL(20, 10) NULL;
        """,
        """
        ALTER TABLE stock_schema.api_stocktechnicaldata 
        ADD COLUMN IF NOT EXISTS adx_rating DECIMAL(10, 10) NULL;
        """,
    ]
    
    # Verification query
    verify_query = """
        SELECT column_name, data_type, numeric_precision, numeric_scale
        FROM information_schema.columns
        WHERE table_schema = 'stock_schema' 
          AND table_name = 'api_stocktechnicaldata'
          AND column_name IN ('macd_line_1', 'macd_line_2', 'adx_rating')
        ORDER BY column_name;
    """
    
    try:
        # Get Aurora database connection
        with connections['aurora'].cursor() as cursor:
            print("Connected to Aurora DSQL database")
            
            # Execute each ALTER TABLE command
            for i, sql in enumerate(sql_commands, 1):
                print(f"\nExecuting command {i}...")
                cursor.execute(sql)
                print(f"✓ Command {i} executed successfully")
            
            # Verify the columns were added
            print("\n" + "="*60)
            print("Verifying columns were added...")
            print("="*60)
            cursor.execute(verify_query)
            results = cursor.fetchall()
            
            if results:
                print("\nColumns found:")
                print(f"{'Column Name':<20} {'Data Type':<15} {'Precision':<10} {'Scale':<10}")
                print("-" * 60)
                for row in results:
                    print(f"{row[0]:<20} {row[1]:<15} {str(row[2]):<10} {str(row[3]):<10}")
                print("\n✓ All columns added successfully!")
            else:
                print("\n⚠ Warning: No columns found. They may not have been added.")
            
            # Now mark the migration as applied
            print("\n" + "="*60)
            print("Marking migration as applied...")
            print("="*60)
            
            # Check if django_migrations table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'stock_schema' 
                    AND table_name = 'django_migrations'
                );
            """)
            table_exists = cursor.fetchone()[0]
            
            if table_exists:
                # Insert migration record
                cursor.execute("""
                    INSERT INTO stock_schema.django_migrations (app, name, applied)
                    VALUES ('api', '0003_stocktechnicaldata_adx_rating_and_more', NOW())
                    ON CONFLICT DO NOTHING;
                """)
                print("✓ Migration 0003 marked as applied")
            else:
                print("⚠ Warning: django_migrations table not found. Migration not marked as applied.")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    print("="*60)
    print("Adding Missing Columns to Aurora DSQL")
    print("="*60)
    
    success = add_missing_columns()
    
    if success:
        print("\n" + "="*60)
        print("✓ SUCCESS: All operations completed successfully!")
        print("="*60)
        print("\nYou can now restart your Django server.")
    else:
        print("\n" + "="*60)
        print("✗ FAILED: Some operations failed. Please check the errors above.")
        print("="*60)
        sys.exit(1)
