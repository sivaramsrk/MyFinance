#!/usr/bin/env python
"""
Check if there's any data in the Aurora DSQL table and recreate it with correct schema.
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

def check_and_recreate_table():
    """Check for data and recreate the table with correct schema."""
    
    try:
        with connections['aurora'].cursor() as cursor:
            print("Connected to Aurora DSQL database")
            
            # Check if there's any data
            print("\nChecking for existing data...")
            cursor.execute("SELECT COUNT(*) FROM stock_schema.api_stocktechnicaldata;")
            count = cursor.fetchone()[0]
            print(f"Found {count} records in the table")
            
            if count > 0:
                print("\n⚠ WARNING: Table contains data!")
                print("Cannot recreate table without losing data.")
                print("\nSince Aurora DSQL doesn't support:")
                print("  - ALTER COLUMN TYPE")
                print("  - DROP COLUMN")
                print("\nThe only solution is to:")
                print("  1. Export the data")
                print("  2. Drop and recreate the table")
                print("  3. Re-import the data")
                return False
            
            print("\n✓ Table is empty, safe to recreate")
            
            # Drop the table
            print("\nDropping table...")
            cursor.execute("DROP TABLE IF EXISTS stock_schema.api_stocktechnicaldata CASCADE;")
            print("✓ Table dropped")
            
            # Recreate using Django migrations
            print("\nTable will be recreated when you run migrations.")
            print("Run: python manage.py migrate --database=aurora")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    print("="*60)
    print("Checking Aurora DSQL Table")
    print("="*60)
    
    success = check_and_recreate_table()
    
    if success:
        print("\n" + "="*60)
        print("✓ Table dropped successfully")
        print("="*60)
        print("\nNext steps:")
        print("1. Run: python manage.py migrate --database=aurora")
        print("2. Upload your CSV data")
    else:
        print("\n" + "="*60)
        print("Manual intervention required")
        print("="*60)
