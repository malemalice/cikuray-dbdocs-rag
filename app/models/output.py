"""
Output data models for generated documents.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime


@dataclass
class BusinessSummary:
    """Business-focused summary of the schema."""
    total_business_domains: int
    primary_domains: List[str]
    data_quality_score: float
    complexity_level: str
    key_business_entities: List[Dict[str, Any]]
    business_processes: List[Dict[str, Any]]
    recommended_kpis: List[Dict[str, Any]]


@dataclass
class DataDictionary:
    """Data dictionary with business definitions."""
    tables: Dict[str, Dict[str, Any]]
    columns: Dict[str, Dict[str, Any]]
    relationships: Dict[str, Dict[str, Any]]
    business_terms: List[str]
    data_quality_insights: List[str]


@dataclass
class BusinessMetrics:
    """Identified business metrics and KPIs."""
    metrics: List[Dict[str, Any]]
    kpis: List[Dict[str, Any]]
    calculations: List[Dict[str, Any]]
    data_sources: List[Dict[str, Any]]


@dataclass
class SchemaOutput:
    """Complete schema output structure."""
    metadata: Dict[str, Any]
    tables: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    business_summary: BusinessSummary
    data_dictionary: DataDictionary
    erd_description: str
    business_metrics: BusinessMetrics
    scan_timestamp: datetime
    version: str = "1.0.0"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "metadata": self.metadata,
            "tables": self.tables,
            "relationships": self.relationships,
            "business_summary": {
                "total_business_domains": self.business_summary.total_business_domains,
                "primary_domains": self.business_summary.primary_domains,
                "data_quality_score": self.business_summary.data_quality_score,
                "complexity_level": self.business_summary.complexity_level,
                "key_business_entities": self.business_summary.key_business_entities,
                "business_processes": self.business_summary.business_processes,
                "recommended_kpis": self.business_summary.recommended_kpis
            },
            "data_dictionary": {
                "tables": self.data_dictionary.tables,
                "columns": self.data_dictionary.columns,
                "relationships": self.data_dictionary.relationships,
                "business_terms": self.data_dictionary.business_terms,
                "data_quality_insights": self.data_dictionary.data_quality_insights
            },
            "erd_description": self.erd_description,
            "business_metrics": {
                "metrics": self.business_metrics.metrics,
                "kpis": self.business_metrics.kpis,
                "calculations": self.business_metrics.calculations,
                "data_sources": self.business_metrics.data_sources
            },
            "scan_timestamp": self.scan_timestamp.isoformat(),
            "version": self.version
        }
