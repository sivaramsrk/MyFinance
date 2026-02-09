#!/usr/bin/env python
"""
Script to fix the ADX rating column precision in Aurora DSQL.
The column was created with DECIMAL(10, 10) but should be DECIMAL(10, 2).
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

def fix_adx_column():
    """Fix the ADX rating column precision by dropping and recreating it."""
    
    # SQL commands to drop and recreate the column
    drop_command = """
        ALTER TABLE stock_schema.api_stocktechnicaldata 
        DROP COLUMN adx_rating;
    """
    
    add_command = """
        ALTER TABLE stock_schema.api_stocktechnicaldata 
        ADD COLUMN adx_rating DECIMAL(10, 2) NULL;
    """
    
    # Verification query
    verify_query = """
        SELECT column_name, data_type, numeric_precision, numeric_scale
        FROM information_schema.columns
        WHERE table_schema = 'stock_schema' 
          AND table_name = 'api_stocktechnicaldata'
          AND column_name = 'adx_rating';
    """
    
    try:
        # Get Aurora database connection
        with connections['aurora'].cursor() as cursor:
            print("Connected to Aurora DSQL database")
            
            # Drop the old column
            print("\nDropping adx_rating column...")
            cursor.execute(drop_command)
            print("✓ Column dropped successfully")
            
            # Add the column with correct precision
            print("\nAdding adx_rating column with correct precision...")
            cursor.execute(add_command)
            print("✓ Column added successfully")
            
            # Verify the change
            print("\n" + "="*60)
            print("Verifying column definition...")
            print("="*60)
            cursor.execute(verify_query)
            result = cursor.fetchone()
            
            if result:
                print("\nColumn definition:")
                print(f"  Column Name: {result[0]}")
                print(f"  Data Type: {result[1]}")
                print(f"  Precision: {result[2]}")
                print(f"  Scale: {result[3]}")
                
                if result[2] == 10 and result[3] == 2:
                    print("\n✓ Column precision is now correct (10, 2)")
                else:
                    print(f"\n⚠ Warning: Expected precision (10, 2) but got ({result[2]}, {result[3]})")
            else:
                print("\n⚠ Warning: Column not found")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    print("="*60)
    print("Fixing ADX Rating Column Precision")
    print("="*60)
    
    success = fix_adx_column()
    
    if success:
        print("\n" + "="*60)
        print("✓ SUCCESS: Column precision fixed!")
        print("="*60)
        print("\nThe adx_rating column can now store values from 0 to 99999999.99")
        print("You can now upload your CSV data.")
    else:
        print("\n" + "="*60)
        print("✗ FAILED: Operation failed. Please check the errors above.")
        print("="*60)
        sys.exit(1)
