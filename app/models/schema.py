"""
Database schema data models.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Column:
    """Database column information."""
    name: str
    data_type: str
    is_nullable: bool
    column_default: Optional[str]
    ordinal_position: int
    character_maximum_length: Optional[int] = None
    numeric_precision: Optional[int] = None
    numeric_scale: Optional[int] = None
    business_meaning: Optional[str] = None
    data_quality_score: Optional[float] = None
    business_metrics: List[str] = field(default_factory=list)
    validation_rules: List[str] = field(default_factory=list)


@dataclass
class Table:
    """Database table information."""
    name: str
    schema: str
    columns: List[Column]
    primary_keys: List[str] = field(default_factory=list)
    indexes: List[str] = field(default_factory=list)
    business_purpose: Optional[str] = None
    business_domain: Optional[str] = None
    usage_patterns: List[str] = field(default_factory=list)
    data_quality_insights: List[str] = field(default_factory=list)
    confidence_score: Optional[float] = None

    @property
    def column_count(self) -> int:
        """Get the number of columns in the table."""
        return len(self.columns)

    @property
    def has_primary_key(self) -> bool:
        """Check if the table has a primary key."""
        return len(self.primary_keys) > 0

    @property
    def has_indexes(self) -> bool:
        """Check if the table has indexes."""
        return len(self.indexes) > 0


@dataclass
class Relationship:
    """Database relationship information."""
    source_table: str
    source_column: str
    target_table: str
    target_column: str
    constraint_name: str
    business_process: Optional[str] = None
    data_flow_description: Optional[str] = None
    impact_level: Optional[str] = None
    business_rules: List[str] = field(default_factory=list)

    @property
    def is_self_referencing(self) -> bool:
        """Check if the relationship is self-referencing."""
        return self.source_table == self.target_table


@dataclass
class DatabaseSchema:
    """Complete database schema information."""
    database_name: str
    database_type: str
    schema_name: str
    tables: List[Table]
    relationships: List[Relationship]
    scan_timestamp: datetime
    version: str = "1.0.0"
    total_tables: int = 0
    total_columns: int = 0
    total_relationships: int = 0
    scan_duration_seconds: Optional[float] = None

    def __post_init__(self):
        """Calculate totals after initialization."""
        self.total_tables = len(self.tables)
        self.total_columns = sum(table.column_count for table in self.tables)
        self.total_relationships = len(self.relationships)

    def get_table(self, table_name: str) -> Optional[Table]:
        """Get a table by name."""
        for table in self.tables:
            if table.name == table_name:
                return table
        return None

    def get_table_relationships(self, table_name: str) -> List[Relationship]:
        """Get all relationships for a specific table."""
        return [
            rel for rel in self.relationships
            if rel.source_table == table_name or rel.target_table == table_name
        ]

    def get_foreign_key_tables(self, table_name: str) -> List[str]:
        """Get tables that reference the given table."""
        return [
            rel.source_table for rel in self.relationships
            if rel.target_table == table_name
        ]

    def get_referenced_tables(self, table_name: str) -> List[str]:
        """Get tables that the given table references."""
        return [
            rel.target_table for rel in self.relationships
            if rel.source_table == table_name
        ]
