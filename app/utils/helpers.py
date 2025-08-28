"""
Helper utility functions for the Database Schema to RAG tool.
"""

import os
from datetime import datetime
from typing import Union
from ..config import DatabaseConfig
from ..database import PostgreSQLScanner, MySQLScanner


def get_database_scanner(config: DatabaseConfig) -> Union[PostgreSQLScanner, MySQLScanner]:
    """
    Get the appropriate database scanner based on configuration.
    
    Args:
        config: Database configuration object
        
    Returns:
        Database scanner instance (PostgreSQL or MySQL)
        
    Raises:
        ValueError: If database type is not supported
    """
    # Use the database_type from config first (most reliable)
    if hasattr(config, 'database_type') and config.database_type:
        if config.database_type.lower() == 'postgresql':
            return PostgreSQLScanner(config)
        elif config.database_type.lower() == 'mysql':
            return MySQLScanner(config)
    
    # Fallback to port-based detection
    if config.port == 5432:
        return PostgreSQLScanner(config)
    elif config.port == 3306:
        return MySQLScanner(config)
    else:
        # Try to determine by database name pattern or other heuristics
        if config.database.lower().endswith('_db') or config.database.lower().endswith('_mysql'):
            return MySQLScanner(config)
        elif config.database.lower().endswith('_pg') or config.database.lower().endswith('_postgres'):
            return PostgreSQLScanner(config)
        else:
            # Default to PostgreSQL for unknown cases
            print(f"⚠️  Unknown database type, defaulting to PostgreSQL for port {config.port}")
            return PostgreSQLScanner(config)


def create_output_directory(base_dir: str = "./output") -> str:
    """
    Create a timestamped output directory.
    
    Args:
        base_dir: Base output directory path
        
    Returns:
        Path to the created output directory
    """
    # Create base directory if it doesn't exist
    os.makedirs(base_dir, exist_ok=True)
    
    # Create timestamped subdirectory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(base_dir, f"schema_analysis_{timestamp}")
    
    # Create the output directory
    os.makedirs(output_dir, exist_ok=True)
    
    return output_dir


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file system operations.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Replace invalid characters with underscores
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = "unnamed"
    
    return filename


def get_database_type_from_port(port: int) -> str:
    """
    Determine database type from port number.
    
    Args:
        port: Database port number
        
    Returns:
        Database type string
    """
    if port == 5432:
        return "postgresql"
    elif port == 3306:
        return "mysql"
    else:
        return "unknown"


def validate_connection_string(connection_string: str) -> bool:
    """
    Validate database connection string format.
    
    Args:
        connection_string: Database connection string
        
    Returns:
        True if valid, False otherwise
    """
    try:
        from urllib.parse import urlparse
        
        # Use proper URL parsing to handle complex database names
        parsed = urlparse(connection_string)
        
        # Check for supported schemes
        if parsed.scheme not in ['postgresql', 'mysql']:
            return False
        
        # Check for required components
        if not parsed.hostname:
            return False
        
        if not parsed.username:
            return False
        
        if not parsed.password:
            return False
        
        if not parsed.path or parsed.path == '/':
            return False
        
        # Check port is valid
        if parsed.port and not (1 <= parsed.port <= 65535):
            return False
        
        return True
        
    except Exception:
        return False


def get_schema_file_paths(output_dir: str) -> dict:
    """
    Get the file paths for all schema output files.
    
    Args:
        output_dir: Base output directory
        
    Returns:
        Dictionary mapping file types to file paths
    """
    return {
        "complete_schema": os.path.join(output_dir, "complete_schema.json"),
        "business_summary": os.path.join(output_dir, "business_summary.json"),
        "data_dictionary": os.path.join(output_dir, "data_dictionary.json"),
        "relationships": os.path.join(output_dir, "relationships.json"),
        "business_metrics": os.path.join(output_dir, "business_metrics.json"),
        "erd_description": os.path.join(output_dir, "erd_description.md"),
        "metadata": os.path.join(output_dir, "metadata.json")
    }
