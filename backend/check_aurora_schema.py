#!/usr/bin/env python
"""
Script to check the current schema of api_stocktechnicaldata table in Aurora DSQL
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

def check_aurora_schema():
    """Check the current schema of the api_stocktechnicaldata table."""
    
    # Use the aurora database connection
    with connections['aurora'].cursor() as cursor:
        # Get table schema
        cursor.execute("""
            SELECT column_name, data_type, character_maximum_length, 
                   numeric_precision, numeric_scale, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = 'api_stocktechnicaldata'
            ORDER BY ordinal_position;
        """)
        
        print("=" * 80)
        print("Current Aurora DSQL Table Schema: api_stocktechnicaldata")
        print("=" * 80)
        
        rows = cursor.fetchall()
        if not rows:
            print("❌ Table does not exist!")
            return
        
        for row in rows:
            col_name, data_type, max_len, num_prec, num_scale, nullable, default = row
            
            type_info = data_type
            if max_len:
                type_info += f"({max_len})"
            elif num_prec and num_scale is not None:
                type_info += f"({num_prec},{num_scale})"
            
            null_info = "NULL" if nullable == "YES" else "NOT NULL"
            default_info = f" DEFAULT {default}" if default else ""
            
            print(f"{col_name:<35} {type_info:<25} {null_info}{default_info}")
        
        print("=" * 80)

if __name__ == '__main__':
    check_aurora_schema()
