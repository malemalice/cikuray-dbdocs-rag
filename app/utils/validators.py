"""
Validation utility functions for the Database Schema to RAG tool.
"""

import re
from typing import List, Dict, Any
from ..config import DatabaseConfig


def validate_database_config(config: DatabaseConfig) -> List[str]:
    """
    Validate database configuration and return list of validation errors.
    
    Args:
        config: Database configuration object
        
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    # Validate host
    if not config.host or not config.host.strip():
        errors.append("Database host is required")
    elif not is_valid_hostname(config.host):
        errors.append("Invalid database host format")
    
    # Validate port
    if not (1 <= config.port <= 65535):
        errors.append("Database port must be between 1 and 65535")
    
    # Validate database name
    if not config.database or not config.database.strip():
        errors.append("Database name is required")
    elif not is_valid_database_name(config.database.strip()):
        errors.append("Invalid database name format")
    
    # Validate username
    if not config.username or not config.username.strip():
        errors.append("Database username is required")
    elif not is_valid_username(config.username):
        errors.append("Invalid username format")
    
    # Validate password
    if not config.password:
        errors.append("Database password is required")
    
    # Validate schema (for PostgreSQL)
    if config.port == 5432:  # PostgreSQL
        if not config.schema or not config.schema.strip():
            errors.append("Schema name is required for PostgreSQL")
        elif not is_valid_schema_name(config.schema):
            errors.append("Invalid schema name format")
    
    # Validate timeouts
    if config.connection_timeout < 1:
        errors.append("Connection timeout must be at least 1 second")
    
    if config.query_timeout < 1:
        errors.append("Query timeout must be at least 1 second")
    
    return errors


def is_valid_hostname(hostname: str) -> bool:
    """
    Validate hostname format.
    
    Args:
        hostname: Hostname to validate
        
    Returns:
        True if valid hostname format
    """
    if not hostname:
        return False
    
    # Allow localhost, IP addresses, and valid hostnames
    if hostname.lower() in ['localhost', '127.0.0.1', '::1']:
        return True
    
    # Check for valid IP address
    if is_valid_ip_address(hostname):
        return True
    
    # Check for valid hostname format
    hostname_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
    return bool(re.match(hostname_pattern, hostname))


def is_valid_ip_address(ip: str) -> bool:
    """
    Validate IP address format.
    
    Args:
        ip: IP address to validate
        
    Returns:
        True if valid IP address format
    """
    # IPv4 pattern
    ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if re.match(ipv4_pattern, ip):
        parts = ip.split('.')
        return all(0 <= int(part) <= 255 for part in parts)
    
    # IPv6 pattern (simplified)
    ipv6_pattern = r'^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'
    return bool(re.match(ipv6_pattern, ip))


def is_valid_database_name(db_name: str) -> bool:
    """
    Validate database name format.
    
    Args:
        db_name: Database name to validate
        
    Returns:
        True if valid database name format
    """
    if not db_name:
        return False
    
    # Very permissive validation for database names
    # Allow almost any reasonable database name pattern
    
    # Check for obviously invalid characters
    invalid_chars = ['/', '\\', '"', "'", '`', '\n', '\r', '\t', '\0']
    if any(char in db_name for char in invalid_chars):
        print(f"   Debug: Database name '{db_name}' contains invalid characters")
        return False
    
    # Check length (most databases have reasonable limits)
    if len(db_name) > 255:
        print(f"   Debug: Database name '{db_name}' is too long ({len(db_name)} chars)")
        return False
    
    # Check for leading/trailing spaces
    if db_name != db_name.strip():
        print(f"   Debug: Database name '{db_name}' has leading/trailing spaces")
        return False
    
    # If it passes all these checks, it's probably valid
    return True


def is_valid_schema_name(schema_name: str) -> bool:
    """
    Validate schema name format.
    
    Args:
        schema_name: Schema name to validate
        
    Returns:
        True if valid schema name format
    """
    if not schema_name:
        return False
    
    # Schema names should be alphanumeric with underscores
    # Should not start with numbers
    schema_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
    return bool(re.match(schema_pattern, schema_name))


def is_valid_username(username: str) -> bool:
    """
    Validate username format.
    
    Args:
        username: Username to validate
        
    Returns:
        True if valid username format
    """
    if not username:
        return False
    
    # Usernames should be alphanumeric with underscores
    # Should not start with numbers
    username_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
    return bool(re.match(username_pattern, username))


def validate_table_name(table_name: str) -> bool:
    """
    Validate table name format.
    
    Args:
        table_name: Table name to validate
        
    Returns:
        True if valid table name format
    """
    if not table_name:
        return False
    
    # Table names should be alphanumeric with underscores
    # Should not start with numbers
    table_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
    return bool(re.match(table_pattern, table_name))


def validate_column_name(column_name: str) -> bool:
    """
    Validate column name format.
    
    Args:
        column_name: Column name to validate
        
    Returns:
        True if valid column name format
    """
    if not column_name:
        return False
    
    # Column names should be alphanumeric with underscores
    # Should not start with numbers
    column_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*$'
    return bool(re.match(column_pattern, column_name))


def validate_data_type(data_type: str) -> bool:
    """
    Validate SQL data type format.
    
    Args:
        data_type: Data type to validate
        
    Returns:
        True if valid data type format
    """
    if not data_type:
        return False
    
    # Common SQL data types
    valid_types = [
        # Numeric types
        'int', 'integer', 'bigint', 'smallint', 'tinyint',
        'decimal', 'numeric', 'float', 'double', 'real',
        # Character types
        'char', 'varchar', 'text', 'longtext', 'mediumtext',
        'nchar', 'nvarchar', 'ntext',
        # Date/time types
        'date', 'time', 'datetime', 'timestamp', 'year',
        # Binary types
        'binary', 'varbinary', 'blob', 'longblob', 'mediumblob',
        # Boolean types
        'boolean', 'bool',
        # JSON types
        'json', 'jsonb'
    ]
    
    # Check if data type matches any valid type (case insensitive)
    return data_type.lower() in valid_types


def validate_schema_data(schema_data: Dict[str, Any]) -> List[str]:
    """
    Validate schema data structure and content.
    
    Args:
        schema_data: Schema data dictionary to validate
        
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    # Check required top-level keys
    required_keys = ['database_name', 'database_type', 'schema_name', 'tables', 'relationships']
    for key in required_keys:
        if key not in schema_data:
            errors.append(f"Missing required key: {key}")
    
    # Validate tables
    if 'tables' in schema_data:
        if not isinstance(schema_data['tables'], list):
            errors.append("Tables must be a list")
        else:
            for i, table in enumerate(schema_data['tables']):
                if not isinstance(table, dict):
                    errors.append(f"Table at index {i} must be a dictionary")
                else:
                    table_errors = validate_table_data(table, i)
                    errors.extend(table_errors)
    
    # Validate relationships
    if 'relationships' in schema_data:
        if not isinstance(schema_data['relationships'], list):
            errors.append("Relationships must be a list")
        else:
            for i, rel in enumerate(schema_data['relationships']):
                if not isinstance(rel, dict):
                    errors.append(f"Relationship at index {i} must be a dictionary")
                else:
                    rel_errors = validate_relationship_data(rel, i)
                    errors.extend(rel_errors)
    
    return errors


def validate_table_data(table: Dict[str, Any], index: int) -> List[str]:
    """
    Validate individual table data.
    
    Args:
        table: Table data dictionary
        index: Table index for error reporting
        
    Returns:
        List of validation error messages
    """
    errors = []
    
    # Check required table keys
    required_keys = ['name', 'schema', 'columns']
    for key in required_keys:
        if key not in table:
            errors.append(f"Table {index}: Missing required key: {key}")
    
    # Validate table name
    if 'name' in table and not validate_table_name(str(table['name'])):
        errors.append(f"Table {index}: Invalid table name: {table['name']}")
    
    # Validate columns
    if 'columns' in table:
        if not isinstance(table['columns'], list):
            errors.append(f"Table {index}: Columns must be a list")
        else:
            for j, column in enumerate(table['columns']):
                if not isinstance(column, dict):
                    errors.append(f"Table {index}, Column {j}: Must be a dictionary")
                else:
                    col_errors = validate_column_data(column, index, j)
                    errors.extend(col_errors)
    
    return errors


def validate_column_data(column: Dict[str, Any], table_index: int, column_index: int) -> List[str]:
    """
    Validate individual column data.
    
    Args:
        column: Column data dictionary
        table_index: Table index for error reporting
        column_index: Column index for error reporting
        
    Returns:
        List of validation error messages
    """
    errors = []
    
    # Check required column keys
    required_keys = ['name', 'data_type', 'is_nullable', 'ordinal_position']
    for key in required_keys:
        if key not in column:
            errors.append(f"Table {table_index}, Column {column_index}: Missing required key: {key}")
    
    # Validate column name
    if 'name' in column and not validate_column_name(str(column['name'])):
        errors.append(f"Table {table_index}, Column {column_index}: Invalid column name: {column['name']}")
    
    # Validate data type
    if 'data_type' in column and not validate_data_type(str(column['data_type'])):
        errors.append(f"Table {table_index}, Column {column_index}: Invalid data type: {column['data_type']}")
    
    # Validate ordinal position
    if 'ordinal_position' in column:
        try:
            pos = int(column['ordinal_position'])
            if pos < 1:
                errors.append(f"Table {table_index}, Column {column_index}: Ordinal position must be positive")
        except (ValueError, TypeError):
            errors.append(f"Table {table_index}, Column {column_index}: Ordinal position must be an integer")
    
    return errors


def validate_relationship_data(relationship: Dict[str, Any], index: int) -> List[str]:
    """
    Validate individual relationship data.
    
    Args:
        relationship: Relationship data dictionary
        index: Relationship index for error reporting
        
    Returns:
        List of validation error messages
    """
    errors = []
    
    # Check required relationship keys
    required_keys = ['source_table', 'source_column', 'target_table', 'target_column', 'constraint_name']
    for key in required_keys:
        if key not in relationship:
            errors.append(f"Relationship {index}: Missing required key: {key}")
    
    # Validate table names
    for key in ['source_table', 'target_table']:
        if key in relationship and not validate_table_name(str(relationship[key])):
            errors.append(f"Relationship {index}: Invalid {key}: {relationship[key]}")
    
    # Validate column names
    for key in ['source_column', 'target_column']:
        if key in relationship and not validate_column_name(str(relationship[key])):
            errors.append(f"Relationship {index}: Invalid {key}: {relationship[key]}")
    
    return errors
