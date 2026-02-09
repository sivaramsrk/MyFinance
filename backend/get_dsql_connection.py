#!/usr/bin/env python3
"""
Generate a PostgreSQL connection string with IAM token for Aurora DSQL.
This token is valid for 15 minutes.

Usage:
    python get_dsql_connection.py
    
Output:
    PostgreSQL connection string that can be used with psql or VS Code extensions
"""

import boto3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_dsql_connection_string():
    """Generate connection string with fresh IAM token."""
    
    # Get configuration from environment
    region = os.environ.get('AWS_REGION', 'ap-northeast-2')
    endpoint = os.environ.get('AURORA_DB_HOST')
    db_name = os.environ.get('AURORA_DB_NAME', 'postgres')
    user = os.environ.get('AURORA_DB_USER', 'admin')
    port = os.environ.get('AURORA_DB_PORT', '5432')
    
    if not endpoint:
        print("ERROR: AURORA_DB_HOST not set in .env file")
        return None
    
    try:
        # Create DSQL client
        client = boto3.client('dsql', region_name=region)
        
        # Generate admin token
        if user.lower() == 'admin':
            token = client.generate_db_connect_admin_auth_token(
                Hostname=endpoint,
                Region=region
            )
            print(f"✓ Generated admin IAM token (valid for 15 minutes)")
        else:
            token = client.generate_db_connect_auth_token(
                Hostname=endpoint,
                Region=region
            )
            print(f"✓ Generated IAM token for user '{user}' (valid for 15 minutes)")
        
        # Build connection string
        # URL-encode the token for safety
        from urllib.parse import quote_plus
        encoded_token = quote_plus(token)
        
        connection_string = f"postgresql://{user}:{encoded_token}@{endpoint}:{port}/{db_name}?sslmode=require"
        
        print(f"\n{'='*80}")
        print(f"Connection Details:")
        print(f"{'='*80}")
        print(f"Host:     {endpoint}")
        print(f"Port:     {port}")
        print(f"Database: {db_name}")
        print(f"User:     {user}")
        print(f"Region:   {region}")
        print(f"\n{'='*80}")
        print(f"Connection String (copy this):")
        print(f"{'='*80}")
        print(connection_string)
        print(f"{'='*80}")
        
        print(f"\n{'='*80}")
        print(f"For psql command line:")
        print(f"{'='*80}")
        print(f"psql \"{connection_string}\"")
        print(f"{'='*80}")
        
        return connection_string
        
    except Exception as e:
        print(f"ERROR: Failed to generate IAM token: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    generate_dsql_connection_string()
