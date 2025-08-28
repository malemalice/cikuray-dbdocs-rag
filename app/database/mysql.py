"""
MySQL database schema scanner implementation.
"""

import mysql.connector
from typing import List, Optional
from ..models.schema import Column, Table, Relationship
from ..database.base import BaseScanner
from ..config import DatabaseConfig


class MySQLScanner(BaseScanner):
    """MySQL database schema scanner."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize MySQL scanner."""
        super().__init__(config)
        self.connection_params = self._build_connection_params()
    
    def _build_connection_params(self) -> dict:
        """Build MySQL connection parameters."""
        return {
            'host': self.config.host,
            'port': self.config.port,
            'user': self.config.username,
            'password': self.config.password,
            'database': self.config.database,
            'charset': 'utf8mb4',
            'autocommit': True,
            'connect_timeout': self.config.connection_timeout,
            'ssl_disabled': self.config.ssl_mode == "disable"
        }
    
    def connect(self):
        """Establish MySQL connection."""
        try:
            self.connection = mysql.connector.connect(**self.connection_params)
            # Set session timeout
            with self.connection.cursor() as cursor:
                cursor.execute(f"SET SESSION wait_timeout = {self.config.query_timeout}")
                cursor.execute(f"SET SESSION interactive_timeout = {self.config.query_timeout}")
        except mysql.connector.Error as e:
            raise ConnectionError(f"Failed to connect to MySQL: {e}")
    
    def disconnect(self):
        """Close MySQL connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def get_tables(self) -> List[str]:
        """Get list of table names in the database."""
        query = """
        SELECT TABLE_NAME
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s
          AND TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME;
        """
        
        results = self._execute_query(query, (self.config.database,))
        return [row[0] for row in results]
    
    def get_table_columns(self, table_name: str) -> List[Column]:
        """Get column information for a specific table using information_schema.COLUMNS."""
        query = """
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE = 'YES' as IS_NULLABLE,
            COLUMN_DEFAULT,
            ORDINAL_POSITION,
            CHARACTER_MAXIMUM_LENGTH,
            NUMERIC_PRECISION,
            NUMERIC_SCALE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION;
        """
        
        results = self._execute_query(query, (self.config.database, table_name))
        columns = []
        
        for row in results:
            column = Column(
                name=row[0],
                data_type=row[1],
                is_nullable=row[2],
                column_default=row[3],
                ordinal_position=row[4],
                character_maximum_length=row[5],
                numeric_precision=row[6],
                numeric_scale=row[7]
            )
            columns.append(column)
        
        return columns
    
    def get_primary_keys(self, table_name: str) -> List[str]:
        """Get primary key columns for a specific table."""
        query = """
        SELECT
            COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
          AND CONSTRAINT_NAME = 'PRIMARY'
        ORDER BY ORDINAL_POSITION;
        """
        
        results = self._execute_query(query, (self.config.database, table_name))
        return [row[0] for row in results]
    
    def get_indexes(self, table_name: str) -> List[str]:
        """Get index information for a specific table."""
        query = """
        SELECT
            INDEX_NAME,
            COLUMN_NAME,
            NON_UNIQUE,
            SEQ_IN_INDEX
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
        ORDER BY INDEX_NAME, SEQ_IN_INDEX;
        """
        
        results = self._execute_query(query, (self.config.database, table_name))
        
        # Group indexes by name
        indexes = {}
        for row in results:
            index_name = row[0]
            column_name = row[1]
            non_unique = row[2]
            
            if index_name not in indexes:
                indexes[index_name] = {
                    'columns': [],
                    'unique': not non_unique
                }
            indexes[index_name]['columns'].append(column_name)
        
        # Format index information
        formatted_indexes = []
        for index_name, index_info in indexes.items():
            unique_text = "UNIQUE" if index_info['unique'] else "NON-UNIQUE"
            columns_text = ", ".join(index_info['columns'])
            formatted_indexes.append(f"{index_name} ({unique_text}): {columns_text}")
        
        return formatted_indexes
    
    def get_foreign_keys(self) -> List[Relationship]:
        """Get foreign key relationships using information_schema.KEY_COLUMN_USAGE."""
        query = """
        SELECT
            TABLE_NAME AS source_table,
            COLUMN_NAME AS source_column,
            REFERENCED_TABLE_NAME AS target_table,
            REFERENCED_COLUMN_NAME AS target_column,
            CONSTRAINT_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s
          AND REFERENCED_TABLE_NAME IS NOT NULL
        ORDER BY TABLE_NAME, COLUMN_NAME;
        """
        
        results = self._execute_query(query, (self.config.database,))
        relationships = []
        
        for row in results:
            relationship = Relationship(
                source_table=row[0],
                source_column=row[1],
                target_table=row[2],
                target_column=row[3],
                constraint_name=row[4]
            )
            relationships.append(relationship)
        
        return relationships
    
    def _get_database_type(self) -> str:
        """Get the database type identifier."""
        return "mysql"
    
    def get_schema_info(self) -> dict:
        """Get additional schema information."""
        query = """
        SELECT 
            DEFAULT_CHARACTER_SET_NAME,
            DEFAULT_COLLATION_NAME
        FROM information_schema.SCHEMATA
        WHERE SCHEMA_NAME = %s;
        """
        
        results = self._safe_execute_query(query, (self.config.database,), [])
        if results:
            return {
                "schema_name": self.config.database,
                "default_character_set": results[0][0],
                "default_collation": results[0][1]
            }
        return {}
    
    def get_table_constraints(self, table_name: str) -> dict:
        """Get all constraints for a specific table."""
        # Get primary keys
        primary_keys = self.get_primary_keys(table_name)
        
        # Get foreign keys
        foreign_keys_query = """
        SELECT
            COLUMN_NAME,
            REFERENCED_TABLE_NAME,
            REFERENCED_COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
          AND REFERENCED_TABLE_NAME IS NOT NULL;
        """
        
        foreign_keys_results = self._safe_execute_query(
            foreign_keys_query, 
            (self.config.database, table_name), 
            []
        )
        
        foreign_keys = []
        for row in foreign_keys_results:
            foreign_keys.append({
                "column": row[0],
                "referenced_table": row[1],
                "referenced_column": row[2]
            })
        
        # Get unique constraints
        unique_query = """
        SELECT
            INDEX_NAME,
            COLUMN_NAME
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
          AND NON_UNIQUE = 0
          AND INDEX_NAME != 'PRIMARY'
        ORDER BY INDEX_NAME, SEQ_IN_INDEX;
        """
        
        unique_results = self._safe_execute_query(
            unique_query, 
            (self.config.database, table_name), 
            []
        )
        
        # Group unique constraints by index name
        unique_constraints = {}
        for row in unique_results:
            index_name = row[0]
            column_name = row[1]
            if index_name not in unique_constraints:
                unique_constraints[index_name] = []
            unique_constraints[index_name].append(column_name)
        
        constraints = {
            "primary_keys": primary_keys,
            "foreign_keys": foreign_keys,
            "unique_constraints": list(unique_constraints.values()),
            "check_constraints": []  # MySQL doesn't have CHECK constraints in information_schema
        }
        
        return constraints
    
    def get_table_engine_info(self, table_name: str) -> dict:
        """Get table engine and storage information."""
        query = """
        SELECT
            ENGINE,
            TABLE_ROWS,
            AVG_ROW_LENGTH,
            DATA_LENGTH,
            MAX_DATA_LENGTH,
            INDEX_LENGTH,
            AUTO_INCREMENT,
            CREATE_TIME,
            UPDATE_TIME
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s;
        """
        
        results = self._safe_execute_query(query, (self.config.database, table_name), [])
        if results:
            row = results[0]
            return {
                "engine": row[0],
                "estimated_rows": row[1],
                "avg_row_length": row[2],
                "data_length": row[3],
                "max_data_length": row[4],
                "index_length": row[5],
                "auto_increment": row[6],
                "create_time": row[7],
                "update_time": row[8]
            }
        return {}
