from django.db.backends.postgresql.base import DatabaseWrapper as PostgresDatabaseWrapper
from django.db.backends.postgresql.features import DatabaseFeatures as PostgresFeatures
from django.db.backends.postgresql.schema import DatabaseSchemaEditor as PostgresSchemaEditor
import boto3
import os

class DatabaseFeatures(PostgresFeatures):
    """Custom features for Aurora DSQL compatibility."""
    # Aurora DSQL doesn't support IDENTITY constraints
    can_return_columns_from_insert = False
    supports_identity_columns = False

class DatabaseSchemaEditor(PostgresSchemaEditor):
    """Custom schema editor for Aurora DSQL."""
    
    sql_create_column_inline_fk = None
    
    def column_sql(self, model, field, include_default=False):
        """Override to use SERIAL instead of IDENTITY for auto fields."""
        # Get the base column SQL
        sql, params = super().column_sql(model, field, include_default)
        
        if sql and 'GENERATED' in sql and 'IDENTITY' in sql:
            # Replace IDENTITY with SERIAL type
            field_type = field.get_internal_type()
            if field_type == 'BigAutoField':
                # Replace the entire column definition with BIGSERIAL
                sql = sql.split(' NOT NULL')[0]  # Remove everything after the type
                sql = f'"{field.column}" bigserial NOT NULL PRIMARY KEY'
            elif field_type == 'AutoField':
                sql = sql.split(' NOT NULL')[0]
                sql = f'"{field.column}" serial NOT NULL PRIMARY KEY'
            elif field_type == 'SmallAutoField':
                sql = sql.split(' NOT NULL')[0]
                sql = f'"{field.column}" smallserial NOT NULL PRIMARY KEY'
        
        return sql, params
    
    def column_sql(self, model, field, include_default=False):
        """Override to use SERIAL instead of IDENTITY for auto fields."""
        # Get the base column SQL
        sql, params = super().column_sql(model, field, include_default)
        
        if sql and 'GENERATED' in sql and 'IDENTITY' in sql:
            # Replace IDENTITY with SERIAL type
            field_type = field.get_internal_type()
            if field_type == 'BigAutoField':
                # Replace the entire column definition with BIGSERIAL
                sql = sql.split(' NOT NULL')[0]  # Remove everything after the type
                sql = f'"{field.column}" bigserial NOT NULL PRIMARY KEY'
            elif field_type == 'AutoField':
                sql = sql.split(' NOT NULL')[0]
                sql = f'"{field.column}" serial NOT NULL PRIMARY KEY'
            elif field_type == 'SmallAutoField':
                sql = sql.split(' NOT NULL')[0]
                sql = f'"{field.column}" smallserial NOT NULL PRIMARY KEY'
        
        return sql, params
    
    def _create_index_sql(self, model, *, fields=None, **kwargs):
        """Override to handle DSQL-specific index creation."""
        return super()._create_index_sql(model, fields=fields, **kwargs)

class DatabaseWrapper(PostgresDatabaseWrapper):
    # Use our custom features and schema editor classes
    features_class = DatabaseFeatures
    SchemaEditorClass = DatabaseSchemaEditor
    
    def get_connection_params(self):
        params = super().get_connection_params()
        
        # Force SSL for DSQL
        if 'options' not in params:
            params['options'] = {}
        
        # Add SSL requirement
        params['sslmode'] = 'require'
        
        # Generate IAM token for DSQL
        try:
            region = os.environ.get('AWS_REGION', 'us-east-1')
            endpoint = params.get('host')
            
            print(f"[DEBUG] Generating IAM token for endpoint: {endpoint}")
            
            # Check if it's a DSQL endpoint (has .dsql.)
            if endpoint and '.dsql.' in endpoint:
                # For Aurora DSQL, use the 'dsql' client
                client = boto3.client('dsql', region_name=region)
                
                # Check which user we're connecting as
                user = params.get('user', '')
                
                if user.lower() == 'admin':
                    # Use admin token for admin user
                    token = client.generate_db_connect_admin_auth_token(
                        Hostname=endpoint,
                        Region=region
                    )
                else:
                    # Use regular token for custom roles
                    token = client.generate_db_connect_auth_token(
                        Hostname=endpoint,
                        Region=region
                    )
                
                params['password'] = token
                print(f"[DEBUG] IAM token generated successfully for user '{user}' (length: {len(token)})")
            else:
                print(f"[DEBUG] Not a DSQL endpoint, skipping IAM auth")

        except Exception as e:
            # Log error but don't fail - let it try with the password from settings
            print(f"[ERROR] Failed to generate IAM token: {e}")
            import traceback
            traceback.print_exc()
                
        return params
