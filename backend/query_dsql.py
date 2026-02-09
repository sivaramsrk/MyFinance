#!/usr/bin/env python3
"""
Interactive SQL query tool for Aurora DSQL.
Execute SQL queries directly from the command line with automatic IAM authentication.

Usage:
    python query_dsql.py "SELECT * FROM your_table LIMIT 10"
    python query_dsql.py --interactive  # Start interactive mode
"""

import boto3
import os
import sys
import psycopg2
from dotenv import load_dotenv
from tabulate import tabulate

# Load environment variables
load_dotenv()

def get_dsql_connection():
    """Create a connection to Aurora DSQL with IAM authentication."""
    
    # Get configuration from environment
    region = os.environ.get('AWS_REGION', 'ap-northeast-2')
    endpoint = os.environ.get('AURORA_DB_HOST')
    db_name = os.environ.get('AURORA_DB_NAME', 'postgres')
    user = os.environ.get('AURORA_DB_USER', 'admin')
    port = os.environ.get('AURORA_DB_PORT', '5432')
    schema = os.environ.get('AURORA_DB_SCHEMA')
    
    if not endpoint:
        raise ValueError("AURORA_DB_HOST not set in .env file")
    
    # Create DSQL client and generate token
    client = boto3.client('dsql', region_name=region)
    
    if user.lower() == 'admin':
        token = client.generate_db_connect_admin_auth_token(
            Hostname=endpoint,
            Region=region
        )
    else:
        token = client.generate_db_connect_auth_token(
            Hostname=endpoint,
            Region=region
        )
    
    # Connect to database
    conn = psycopg2.connect(
        host=endpoint,
        port=port,
        database=db_name,
        user=user,
        password=token,
        sslmode='require'
    )
    
    # Set schema if specified
    if schema:
        with conn.cursor() as cur:
            cur.execute(f"SET search_path TO {schema}")
    
    return conn

def execute_query(query, fetch=True):
    """Execute a SQL query and return results."""
    
    try:
        conn = get_dsql_connection()
        
        with conn.cursor() as cur:
            cur.execute(query)
            
            if fetch and cur.description:
                # Fetch results for SELECT queries
                columns = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                
                if rows:
                    print(f"\n✓ Query executed successfully. {len(rows)} row(s) returned.\n")
                    print(tabulate(rows, headers=columns, tablefmt='grid'))
                else:
                    print("\n✓ Query executed successfully. No rows returned.\n")
            else:
                # For INSERT, UPDATE, DELETE, etc.
                conn.commit()
                print(f"\n✓ Query executed successfully. {cur.rowcount} row(s) affected.\n")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n✗ Error executing query: {e}\n")
        return False

def interactive_mode():
    """Start interactive SQL query mode."""
    
    print("="*80)
    print("Aurora DSQL Interactive Query Tool")
    print("="*80)
    print("Enter SQL queries (type 'exit' or 'quit' to exit)")
    print("Type 'help' for common commands")
    print("="*80)
    
    while True:
        try:
            query = input("\ndsql> ").strip()
            
            if not query:
                continue
                
            if query.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
                
            if query.lower() == 'help':
                print("\nCommon Commands:")
                print("  \\dt              - List all tables")
                print("  \\d table_name    - Describe table structure")
                print("  \\dn              - List all schemas")
                print("  \\du              - List all users/roles")
                print("  SELECT * FROM table_name LIMIT 10;")
                print("  exit/quit        - Exit interactive mode")
                continue
            
            # Handle psql-style commands
            if query.startswith('\\dt'):
                query = "SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY schemaname, tablename;"
            elif query.startswith('\\d '):
                table_name = query.split()[1]
                query = f"SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_name = '{table_name}' ORDER BY ordinal_position;"
            elif query.startswith('\\dn'):
                query = "SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('pg_catalog', 'information_schema') ORDER BY schema_name;"
            elif query.startswith('\\du'):
                query = "SELECT usename as role_name, usesuper as is_superuser, usecreatedb as can_create_db FROM pg_user ORDER BY usename;"
            
            execute_query(query)
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Type 'exit' to quit.")
        except EOFError:
            print("\nGoodbye!")
            break

def main():
    """Main entry point."""
    
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--interactive', '-i']:
            interactive_mode()
        else:
            # Execute single query from command line
            query = ' '.join(sys.argv[1:])
            execute_query(query)
    else:
        # No arguments, start interactive mode
        interactive_mode()

if __name__ == "__main__":
    main()
