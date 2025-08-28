"""
Schema scanning orchestration service.
"""

import time
from typing import Optional
from ..config import Config
from ..database import PostgreSQLScanner, MySQLScanner
from ..models.schema import DatabaseSchema
from ..utils.helpers import get_database_scanner


class SchemaScannerService:
    """Service for orchestrating database schema scanning operations."""
    
    def __init__(self, config: Config):
        """Initialize the scanner service."""
        self.config = config
        self.scanner = None
        self._setup_scanner()
    
    def _setup_scanner(self):
        """Set up the appropriate database scanner based on configuration."""
        try:
            self.scanner = get_database_scanner(self.config.database)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize database scanner: {e}")
    
    def scan_schema(self) -> DatabaseSchema:
        """Scan the complete database schema."""
        start_time = time.time()
        
        try:
            print(f"🔍 Starting schema scan for {self.config.database.database_type} database...")
            print(f"📊 Target: {self.config.database.database} (Schema: {self.config.database.schema})")
            
            # Perform the schema scan
            schema = self.scanner.scan_schema()
            
            # Calculate scan duration
            scan_duration = time.time() - start_time
            schema.scan_duration_seconds = scan_duration
            
            print(f"✅ Schema scan completed in {scan_duration:.2f} seconds")
            print(f"📋 Found {schema.total_tables} tables, {schema.total_columns} columns, {schema.total_relationships} relationships")
            
            return schema
            
        except Exception as e:
            scan_duration = time.time() - start_time
            print(f"❌ Schema scan failed after {scan_duration:.2f} seconds: {e}")
            raise
    
    def validate_schema(self, schema: DatabaseSchema) -> dict:
        """Validate the scanned schema for completeness and quality."""
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": [],
            "statistics": {
                "total_tables": schema.total_tables,
                "total_columns": schema.total_columns,
                "total_relationships": schema.total_relationships,
                "tables_without_primary_keys": 0,
                "tables_without_indexes": 0,
                "orphaned_tables": 0
            }
        }
        
        # Check for tables without primary keys
        for table in schema.tables:
            if not table.has_primary_key:
                validation_results["statistics"]["tables_without_primary_keys"] += 1
                validation_results["warnings"].append(
                    f"Table '{table.name}' has no primary key"
                )
            
            if not table.has_indexes:
                validation_results["statistics"]["tables_without_indexes"] += 1
                validation_results["warnings"].append(
                    f"Table '{table.name}' has no indexes"
                )
        
        # Check for orphaned tables (no relationships)
        for table in schema.tables:
            table_relationships = schema.get_table_relationships(table.name)
            if not table_relationships:
                validation_results["statistics"]["orphaned_tables"] += 1
                validation_results["warnings"].append(
                    f"Table '{table.name}' has no relationships (orphaned table)"
                )
        
        # Check for potential data quality issues
        for table in schema.tables:
            for column in table.columns:
                if column.data_type.lower() in ['text', 'longtext', 'mediumtext']:
                    if not column.character_maximum_length:
                        validation_results["warnings"].append(
                            f"Column '{table.name}.{column.name}' uses unlimited text type"
                        )
                
                if column.is_nullable and column.name.lower() in ['id', 'key', 'code']:
                    validation_results["warnings"].append(
                        f"Column '{table.name}.{column.name}' is nullable but appears to be an identifier"
                    )
        
        # Set validation status
        if validation_results["errors"]:
            validation_results["is_valid"] = False
        
        return validation_results
    
    def get_schema_summary(self, schema: DatabaseSchema) -> dict:
        """Generate a summary of the scanned schema."""
        # Group tables by column count ranges
        small_tables = [t for t in schema.tables if t.column_count <= 5]
        medium_tables = [t for t in schema.tables if 6 <= t.column_count <= 20]
        large_tables = [t for t in schema.tables if t.column_count > 20]
        
        # Analyze data types distribution
        data_types = {}
        for table in schema.tables:
            for column in table.columns:
                data_types[column.data_type] = data_types.get(column.data_type, 0) + 1
        
        # Find most common table patterns
        table_patterns = {}
        for table in schema.tables:
            pattern = f"{table.column_count}_cols_{'pk' if table.has_primary_key else 'no_pk'}_{'idx' if table.has_indexes else 'no_idx'}"
            table_patterns[pattern] = table_patterns.get(pattern, 0) + 1
        
        summary = {
            "database_info": {
                "name": schema.database_name,
                "type": schema.database_type,
                "schema": schema.schema_name,
                "scan_timestamp": schema.scan_timestamp.isoformat(),
                "version": schema.version
            },
            "table_statistics": {
                "total_tables": schema.total_tables,
                "total_columns": schema.total_columns,
                "total_relationships": schema.total_relationships,
                "small_tables": len(small_tables),
                "medium_tables": len(medium_tables),
                "large_tables": len(large_tables)
            },
            "data_type_distribution": data_types,
            "table_patterns": table_patterns,
            "complexity_score": self._calculate_complexity_score(schema)
        }
        
        return summary
    
    def _calculate_complexity_score(self, schema: DatabaseSchema) -> float:
        """Calculate a complexity score for the schema (0-1, where 1 is most complex)."""
        if schema.total_tables == 0:
            return 0.0
        
        # Factors that increase complexity
        complexity_factors = []
        
        # Table count factor (0-0.3)
        table_factor = min(schema.total_tables / 100.0, 1.0) * 0.3
        complexity_factors.append(table_factor)
        
        # Relationship density factor (0-0.3)
        max_relationships = schema.total_tables * (schema.total_tables - 1) / 2
        if max_relationships > 0:
            relationship_density = schema.total_relationships / max_relationships
            complexity_factors.append(relationship_density * 0.3)
        else:
            complexity_factors.append(0.0)
        
        # Column complexity factor (0-0.2)
        avg_columns = schema.total_columns / schema.total_tables
        column_factor = min(avg_columns / 50.0, 1.0) * 0.2
        complexity_factors.append(column_factor)
        
        # Constraint complexity factor (0-0.2)
        tables_with_constraints = sum(1 for t in schema.tables if t.has_primary_key or t.has_indexes)
        constraint_factor = (tables_with_constraints / schema.total_tables) * 0.2
        complexity_factors.append(constraint_factor)
        
        return min(sum(complexity_factors), 1.0)
    
    def export_schema_metadata(self, schema: DatabaseSchema) -> dict:
        """Export schema metadata for external use."""
        return {
            "metadata": {
                "version": schema.version,
                "scan_timestamp": schema.scan_timestamp.isoformat(),
                "database_name": schema.database_name,
                "database_type": schema.database_type,
                "schema_name": schema.schema_name,
                "total_tables": schema.total_tables,
                "total_columns": schema.total_columns,
                "total_relationships": schema.total_relationships,
                "scan_duration_seconds": schema.scan_duration_seconds
            },
            "tables": [
                {
                    "name": table.name,
                    "schema": table.schema,
                    "column_count": table.column_count,
                    "primary_keys": table.primary_keys,
                    "indexes": table.indexes,
                    "has_primary_key": table.has_primary_key,
                    "has_indexes": table.has_indexes
                }
                for table in schema.tables
            ],
            "relationships": [
                {
                    "source_table": rel.source_table,
                    "source_column": rel.source_column,
                    "target_table": rel.target_table,
                    "target_column": rel.target_column,
                    "constraint_name": rel.constraint_name,
                    "is_self_referencing": rel.is_self_referencing
                }
                for rel in schema.relationships
            ]
        }
