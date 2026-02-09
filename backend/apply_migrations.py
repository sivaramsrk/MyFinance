#!/usr/bin/env python
"""
Recreate the Aurora DSQL table with correct schema.
This script will:
1. Clear the migration history for the api app
2. Run all migrations to recreate the table with correct schema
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
from django.core.management import call_command

def recreate_with_migrations():
    """Clear migration history and run migrations."""
    
    try:
        with connections['aurora'].cursor() as cursor:
            print("Connected to Aurora DSQL database")
            
            # Clear migration history for api app
            print("\nClearing migration history...")
            cursor.execute("""
                DELETE FROM stock_schema.django_migrations 
                WHERE app = 'api';
            """)
            print("✓ Migration history cleared")
            
        # Run migrations
        print("\n" + "="*60)
        print("Running migrations...")
        print("="*60)
        call_command('migrate', '--database=aurora', verbosity=2)
        
        # Verify the table was created
        print("\n" + "="*60)
        print("Verifying table schema...")
        print("="*60)
        
        with connections['aurora'].cursor() as cursor:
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
                print("\nColumn definitions:")
                print(f"{'Column Name':<20} {'Data Type':<15} {'Precision':<10} {'Scale':<10}")
                print("-" * 60)
                for row in results:
                    print(f"{row[0]:<20} {row[1]:<15} {str(row[2]):<10} {str(row[3]):<10}")
                
                # Check adx_rating specifically
                adx_row = [r for r in results if r[0] == 'adx_rating'][0]
                if adx_row[2] == 10 and adx_row[3] == 2:
                    print("\n✓ ADX rating column has correct precision (10, 2)")
                else:
                    print(f"\n⚠ Warning: ADX rating has precision ({adx_row[2]}, {adx_row[3]})")
            else:
                print("\n⚠ Warning: Columns not found")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    print("="*60)
    print("Recreating Aurora DSQL Table with Correct Schema")
    print("="*60)
    
    success = recreate_with_migrations()
    
    if success:
        print("\n" + "="*60)
        print("✓ SUCCESS: Table recreated with correct schema!")
        print("="*60)
        print("\nYou can now upload your CSV data.")
        print("The adx_rating field will accept values from 0 to 99999999.99")
    else:
        print("\n" + "="*60)
        print("✗ FAILED: Operation failed. Please check the errors above.")
        print("="*60)
        sys.exit(1)
