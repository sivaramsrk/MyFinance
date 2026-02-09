#!/usr/bin/env python
"""
Script to add record_date column to Aurora DSQL table
Note: Aurora DSQL has limitations with ALTER TABLE constraints,
so we add as nullable and enforce NOT NULL at application level.
"""
import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paper_trade_backend.settings')
django.setup()

from django.db import connections

def add_record_date_column():
    """Add record_date column to the existing table."""
    
    # Add as nullable - Aurora DSQL doesn't support adding with constraints
    alter_sql = """
    ALTER TABLE api_stocktechnicaldata 
    ADD COLUMN record_date DATE;
    """
    
    # Update existing records to have today's date
    update_sql = """
    UPDATE api_stocktechnicaldata 
    SET record_date = CURRENT_DATE 
    WHERE record_date IS NULL;
    """
    
    with connections['aurora'].cursor() as cursor:
        print("=" * 80)
        print("Adding record_date Column to Aurora DSQL Table")
        print("=" * 80)
        
        print("\n[1/3] Adding record_date column...")
        cursor.execute(alter_sql)
        print("✅ Column added (nullable - will enforce NOT NULL at app level)")
        
        print("\n[2/3] Updating existing records with current date...")
        cursor.execute(update_sql)
        updated_count = cursor.rowcount
        print(f"✅ Updated {updated_count} existing records")
        
        print("\n[3/3] Verifying column was added...")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'api_stocktechnicaldata'
            AND column_name = 'record_date';
        """)
        
        row = cursor.fetchone()
        if row:
            col_name, data_type, nullable = row
            print(f"\n✅ Column verified:")
            print(f"   Name: {col_name}")
            print(f"   Type: {data_type}")
            print(f"   Nullable: {nullable} (enforced at app level)")
        else:
            print("❌ Column not found!")
        
        print("\n" + "=" * 80)
        print("✅ record_date column added successfully!")
        print("   Note: NOT NULL constraint will be enforced in Django model")

if __name__ == '__main__':
    add_record_date_column()
