"""
Abstract base class for database schema scanners.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from ..models.schema import Column, Table, Relationship, DatabaseSchema
from ..config import DatabaseConfig


class BaseScanner(ABC):
    """Abstract base class for database schema scanners."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize the scanner with configuration."""
        self.config = config
        self.connection = None
    
    @abstractmethod
    def connect(self):
        """Establish database connection."""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection."""
        pass
    
    @abstractmethod
    def get_tables(self) -> List[str]:
        """Get list of table names in the schema."""
        pass
    
    @abstractmethod
    def get_table_columns(self, table_name: str) -> List[Column]:
        """Get column information for a specific table."""
        pass
    
    @abstractmethod
    def get_primary_keys(self, table_name: str) -> List[str]:
        """Get primary key columns for a specific table."""
        pass
    
    @abstractmethod
    def get_indexes(self, table_name: str) -> List[str]:
        """Get index information for a specific table."""
        pass
    
    @abstractmethod
    def get_foreign_keys(self) -> List[Relationship]:
        """Get foreign key relationships."""
        pass
    
    def scan_schema(self) -> DatabaseSchema:
        """Scan the complete database schema."""
        try:
            # Connect to database
            self.connect()
            
            # Check schema health first (PostgreSQL only)
            if hasattr(self, 'check_schema_health'):
                health_info = self.check_schema_health()
                if not health_info.get('exists', True):
                    print(f"❌ Schema '{self.config.schema}' does not exist!")
                    print(f"💡 Available schemas: {', '.join(health_info.get('available_schemas', []))}")
                    raise ValueError(f"Schema '{self.config.schema}' does not exist")
            
            # Get all tables
            table_names = self.get_tables()
            
            # Validate table count
            if len(table_names) > 1000:
                print(f"⚠️  Warning: Found {len(table_names)} tables, which seems unusually high!")
                print(f"   Expected around 800 tables based on user input")
                print(f"   This might indicate a schema configuration issue")
                
                # Ask for confirmation to continue
                response = input("   Continue with scanning? (y/N): ").strip().lower()
                if response != 'y':
                    print("   Scanning cancelled by user")
                    raise ValueError("Scanning cancelled due to unexpected table count")
            
            tables = []
            
            # Process each table
            for table_name in table_names:
                columns = self.get_table_columns(table_name)
                primary_keys = self.get_primary_keys(table_name)
                indexes = self.get_indexes(table_name)
                
                table = Table(
                    name=table_name,
                    schema=self.config.schema,
                    columns=columns,
                    primary_keys=primary_keys,
                    indexes=indexes
                )
                tables.append(table)
            
            # Get relationships
            relationships = self.get_foreign_keys()
            
            # Create schema object
            schema = DatabaseSchema(
                database_name=self.config.database,
                database_type=self._get_database_type(),
                schema_name=self.config.schema,
                tables=tables,
                relationships=relationships,
                scan_timestamp=self._get_current_timestamp()
            )
            
            return schema
            
        finally:
            # Always disconnect
            self.disconnect()
    
    @abstractmethod
    def _get_database_type(self) -> str:
        """Get the database type identifier."""
        pass
    
    def _get_current_timestamp(self):
        """Get current timestamp for scan metadata."""
        from datetime import datetime
        return datetime.now()
    
    def _execute_query(self, query: str, params: Optional[tuple] = None):
        """Execute a database query with parameters."""
        if not self.connection:
            raise RuntimeError("Database connection not established")
        
        cursor = self.connection.cursor()
        try:
            cursor.execute(query, params or ())
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def _safe_execute_query(self, query: str, params: Optional[tuple] = None, default=None):
        """Safely execute a query, returning default value on error."""
        try:
            return self._execute_query(query, params)
        except Exception as e:
            # Log error but continue processing
            print(f"Warning: Query failed: {e}")
            return default or []
