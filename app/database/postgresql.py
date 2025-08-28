"""
PostgreSQL database schema scanner implementation.
"""

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    PSYCOPG_VERSION = 2
except ImportError:
    try:
        import psycopg
        PSYCOPG_VERSION = 3
    except ImportError:
        raise ImportError("Neither psycopg2 nor psycopg3 is installed. Please install one of them.")

from typing import List, Optional
from ..models.schema import Column, Table, Relationship
from ..database.base import BaseScanner
from ..config import DatabaseConfig


class PostgreSQLScanner(BaseScanner):
    """PostgreSQL database schema scanner."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize PostgreSQL scanner."""
        super().__init__(config)
        self.connection_string = self._build_connection_string()
    
    def _build_connection_string(self) -> str:
        """Build PostgreSQL connection string with proper URL encoding."""
        from urllib.parse import quote_plus
        
        # URL-encode components to handle special characters like dots, hyphens, etc.
        username = quote_plus(self.config.username)
        password = quote_plus(self.config.password)
        host = self.config.host  # Don't encode host
        database = quote_plus(self.config.database)
        
        ssl_params = ""
        if self.config.ssl_mode != "disable":
            ssl_params = f"?sslmode={self.config.ssl_mode}"
        
        return f"postgresql://{username}:{password}@{host}:{self.config.port}/{database}{ssl_params}"
    
    def connect(self):
        """Establish PostgreSQL connection."""
        try:
            if PSYCOPG_VERSION == 2:
                self.connection = psycopg2.connect(
                    self.connection_string,
                    connect_timeout=self.config.connection_timeout
                )
            else:  # psycopg3
                self.connection = psycopg.connect(
                    self.connection_string,
                    connect_timeout=self.config.connection_timeout
                )
            
            # Set session timeout
            with self.connection.cursor() as cursor:
                cursor.execute(f"SET statement_timeout = {self.config.query_timeout * 1000}")
            
            # Check current search_path to see what schemas are accessible
            with self.connection.cursor() as cursor:
                cursor.execute("SHOW search_path;")
                search_path = cursor.fetchone()[0]
                print(f"🔍 Current search_path: {search_path}")
                
                # Check if our target schema is in the search path
                if self.config.schema not in search_path:
                    print(f"⚠️  Warning: Schema '{self.config.schema}' is not in search_path")
                    print(f"   This might cause issues with table discovery")
                
        except Exception as e:
            raise ConnectionError(f"Failed to connect to PostgreSQL: {e}")
    
    def disconnect(self):
        """Close PostgreSQL connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def get_tables(self) -> List[str]:
        """Get list of table names in the schema."""
        # First, let's check what schemas exist and their table counts
        schema_check_query = """
        SELECT 
            table_schema,
            COUNT(*) as table_count
        FROM information_schema.tables 
        WHERE table_type = 'BASE TABLE'
        GROUP BY table_schema
        ORDER BY table_count DESC;
        """
        
        schema_results = self._execute_query(schema_check_query)
        print(f"🔍 Schema analysis:")
        for row in schema_results:
            schema_name = row[0]  # First element is schema name
            table_count = row[1]  # Second element is count
            print(f"   Schema '{schema_name}': {table_count} tables")
        
        # Now get tables from the specified schema only
        query = """
        SELECT DISTINCT table_name
        FROM information_schema.tables
        WHERE table_schema = %s
          AND table_type = 'BASE TABLE'
        ORDER BY table_name;
        """
        
        results = self._execute_query(query, (self.config.schema,))
        table_count = len(results)
        print(f"📊 Found {table_count} tables in schema '{self.config.schema}'")
        
        # Extract table names from tuples and show first few and last few for verification
        if table_count > 0:
            # Extract table names from tuples (each result is a tuple with one element)
            table_names = [row[0] for row in results]
            
            if table_count <= 10:
                print(f"   Tables: {', '.join(table_names)}")
            else:
                print(f"   First 5: {', '.join(table_names[:5])}")
                print(f"   Last 5: {', '.join(table_names[-5:])}")
        
        # Return the table names as strings, not tuples
        return [row[0] for row in results]
    
    def get_table_columns(self, table_name: str) -> List[Column]:
        """Get column information for a specific table using information_schema.columns."""
        query = """
        SELECT 
            c.column_name,
            c.data_type,
            c.is_nullable = 'YES' as is_nullable,
            c.column_default,
            c.ordinal_position,
            c.character_maximum_length,
            c.numeric_precision,
            c.numeric_scale
        FROM information_schema.columns c
        WHERE c.table_schema = %s
          AND c.table_name = %s
        ORDER BY c.ordinal_position;
        """
        
        results = self._execute_query(query, (self.config.schema, table_name))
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
            kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
        WHERE tc.constraint_type = 'PRIMARY KEY'
          AND tc.table_schema = %s
          AND tc.table_name = %s
        ORDER BY kcu.ordinal_position;
        """
        
        results = self._execute_query(query, (self.config.schema, table_name))
        return [row[0] for row in results]
    
    def get_indexes(self, table_name: str) -> List[str]:
        """Get index information for a specific table."""
        query = """
        SELECT
            indexname,
            indexdef
        FROM pg_indexes
        WHERE schemaname = %s
          AND tablename = %s
        ORDER BY indexname;
        """
        
        results = self._execute_query(query, (self.config.schema, table_name))
        return [f"{row[0]}: {row[1]}" for row in results]
    
    def get_foreign_keys(self) -> List[Relationship]:
        """Get foreign key relationships using information_schema.table_constraints."""
        query = """
        SELECT
            tc.table_name AS source_table,
            kcu.column_name AS source_column,
            ccu.table_name AS target_table,
            ccu.column_name AS target_column,
            tc.constraint_name
        FROM 
            information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = %s
        ORDER BY tc.table_name, kcu.column_name;
        """
        
        results = self._execute_query(query, (self.config.schema,))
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
        return "postgresql"
    
    def get_schema_info(self) -> dict:
        """Get additional schema information."""
        query = """
        SELECT 
            schema_name,
            default_character_set_name,
            default_collation_name
        FROM information_schema.schemata
        WHERE schema_name = %s;
        """
        
        results = self._safe_execute_query(query, (self.config.schema,), [])
        if results:
            return {
                "schema_name": results[0][0],
                "default_character_set": results[0][1],
                "default_collation": results[0][2]
            }
        return {}
    
    def check_schema_health(self) -> dict:
        """Check schema health and identify potential issues."""
        print(f"🔍 Checking schema health for '{self.config.schema}'...")
        
        # Check if schema exists
        schema_exists_query = """
        SELECT EXISTS(
            SELECT 1 FROM information_schema.schemata 
            WHERE schema_name = %s
        );
        """
        
        schema_exists_result = self._execute_query(schema_exists_query, (self.config.schema,))
        schema_exists = schema_exists_result[0][0]
        print(f"   Schema exists: {schema_exists}")
        
        if not schema_exists:
            print(f"   ⚠️  Schema '{self.config.schema}' does not exist!")
            print(f"   🔍 Available schemas:")
            available_schemas_query = """
            SELECT schema_name 
            FROM information_schema.schemata 
            WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
            ORDER BY schema_name;
            """
            available_schemas = self._execute_query(available_schemas_query)
            for schema in available_schemas:
                print(f"      - {schema[0]}")
            return {"exists": False, "available_schemas": [s[0] for s in available_schemas]}
        
        # Check table count by type
        table_types_query = """
        SELECT 
            table_type,
            COUNT(*) as count
        FROM information_schema.tables 
        WHERE table_schema = %s
        GROUP BY table_type
        ORDER BY count DESC;
        """
        
        table_types = self._execute_query(table_types_query, (self.config.schema,))
        print(f"   Table types in schema:")
        for row in table_types:
            table_type = row[0]  # First element is table type
            count = row[1]       # Second element is count
            print(f"      {table_type}: {count}")
        
        return {
            "exists": True,
            "table_types": {row[0]: row[1] for row in table_types}
        }
    
    def get_table_constraints(self, table_name: str) -> dict:
        """Get all constraints for a specific table."""
        query = """
        SELECT
            tc.constraint_name,
            tc.constraint_type,
            kcu.column_name,
            ccu.table_name AS referenced_table,
            ccu.column_name AS referenced_column
        FROM information_schema.table_constraints tc
        LEFT JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
        LEFT JOIN information_schema.constraint_column_usage ccu
            ON ccu.constraint_name = tc.constraint_name
        WHERE tc.table_schema = %s
          AND tc.table_name = %s
        ORDER BY tc.constraint_type, tc.constraint_name;
        """
        
        results = self._safe_execute_query(query, (self.config.schema, table_name), [])
        constraints = {
            "primary_keys": [],
            "foreign_keys": [],
            "unique_constraints": [],
            "check_constraints": []
        }
        
        for row in results:
            constraint_type = row[1]
            if constraint_type == "PRIMARY KEY":
                constraints["primary_keys"].append(row[2])
            elif constraint_type == "FOREIGN KEY":
                constraints["foreign_keys"].append({
                    "column": row[2],
                    "referenced_table": row[3],
                    "referenced_column": row[4]
                })
            elif constraint_type == "UNIQUE":
                constraints["unique_constraints"].append(row[2])
            elif constraint_type == "CHECK":
                constraints["check_constraints"].append(row[2])
        
        return constraints
