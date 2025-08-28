"""
Document generation service for creating RAG-ready outputs.
"""

import json
import os
from typing import Dict, Any, List
from datetime import datetime
from ..models.schema import DatabaseSchema
from ..models.output import BusinessSummary, DataDictionary, BusinessMetrics, SchemaOutput
from ..utils.helpers import get_schema_file_paths


class DocumentGeneratorService:
    """Service for generating RAG-ready document outputs."""
    
    def __init__(self, output_directory: str):
        """Initialize the document generator service."""
        self.output_directory = output_directory
        self.file_paths = get_schema_file_paths(output_directory)
    
    def generate_complete_schema(self, schema: DatabaseSchema, ai_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the complete schema JSON with AI analysis."""
        complete_schema = {
            "metadata": {
                "version": "1.0.0",
                "scan_timestamp": schema.scan_timestamp.isoformat(),
                "database_name": schema.database_name,
                "database_type": schema.database_type,
                "schema_name": schema.schema_name,
                "total_tables": schema.total_tables,
                "total_columns": schema.total_columns,
                "total_relationships": schema.total_relationships,
                "scan_duration_seconds": schema.scan_duration_seconds,
                "ai_analysis_timestamp": datetime.now().isoformat(),
                "generator_version": "1.0.0"
            },
            "tables": self._generate_tables_output(schema.tables, ai_analysis.get('tables', {})),
            "relationships": self._generate_relationships_output(schema.relationships, ai_analysis.get('relationships', {})),
            "business_summary": self._generate_business_summary_output(ai_analysis.get('business_summary', {})),
            "data_dictionary": self._generate_data_dictionary_output(ai_analysis.get('data_dictionary', {})),
            "erd_description": ai_analysis.get('erd_description', {}),
            "business_metrics": self._generate_business_metrics_output(ai_analysis.get('business_metrics', {}))
        }
        
        return complete_schema
    
    def _generate_tables_output(self, tables: List, ai_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate structured table output with AI analysis."""
        tables_output = []
        
        for table in tables:
            table_analysis = ai_analysis.get(table.name, {})
            
            table_output = {
                "name": table.name,
                "schema": table.schema,
                "columns": [
                    {
                        "name": col.name,
                        "data_type": col.data_type,
                        "is_nullable": col.is_nullable,
                        "column_default": col.column_default,
                        "ordinal_position": col.ordinal_position,
                        "character_maximum_length": col.character_maximum_length,
                        "numeric_precision": col.numeric_precision,
                        "numeric_scale": col.numeric_scale,
                        "business_meaning": col.business_meaning,
                        "data_quality_score": col.data_quality_score,
                        "business_metrics": col.business_metrics,
                        "validation_rules": col.validation_rules
                    }
                    for col in table.columns
                ],
                "primary_keys": table.primary_keys,
                "indexes": table.indexes,
                "business_context": {
                    "purpose": table.business_purpose or table_analysis.get('business_purpose'),
                    "domain": table.business_domain or table_analysis.get('business_domain'),
                    "usage_patterns": table.usage_patterns or table_analysis.get('usage_patterns', []),
                    "data_quality_insights": table.data_quality_insights or table_analysis.get('data_quality_insights', []),
                    "confidence_score": table.confidence_score or table_analysis.get('confidence_score', 0.5)
                },
                "statistics": {
                    "column_count": table.column_count,
                    "has_primary_key": table.has_primary_key,
                    "has_indexes": table.has_indexes
                }
            }
            
            tables_output.append(table_output)
        
        return tables_output
    
    def _generate_relationships_output(self, relationships: List, ai_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate structured relationships output with AI analysis."""
        relationships_output = []
        
        for relationship in relationships:
            relationship_analysis = ai_analysis.get(relationship.constraint_name, {})
            
            relationship_output = {
                "source_table": relationship.source_table,
                "source_column": relationship.source_column,
                "target_table": relationship.target_table,
                "target_column": relationship.target_column,
                "constraint_name": relationship.constraint_name,
                "business_context": {
                    "process": relationship.business_process or relationship_analysis.get('business_process'),
                    "data_flow": relationship.data_flow_description or relationship_analysis.get('data_flow'),
                    "impact_level": relationship.impact_level or relationship_analysis.get('impact_level'),
                    "business_rules": relationship.business_rules or relationship_analysis.get('business_rules', [])
                },
                "metadata": {
                    "is_self_referencing": relationship.is_self_referencing
                }
            }
            
            relationships_output.append(relationship_output)
        
        return relationships_output
    
    def _generate_business_summary_output(self, ai_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate business summary output."""
        return {
            "business_overview": ai_analysis.get('business_overview', 'No business overview available'),
            "primary_domains": ai_analysis.get('primary_domains', []),
            "key_entities": ai_analysis.get('key_entities', []),
            "data_quality_assessment": ai_analysis.get('data_quality_assessment', 'No assessment available'),
            "recommendations": ai_analysis.get('recommendations', []),
            "generation_timestamp": datetime.now().isoformat()
        }
    
    def _generate_data_dictionary_output(self, ai_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate data dictionary output."""
        return {
            "table_definitions": ai_analysis.get('table_definitions', []),
            "column_definitions": ai_analysis.get('column_definitions', []),
            "business_terms": ai_analysis.get('business_terms', []),
            "data_quality_insights": ai_analysis.get('data_quality_insights', []),
            "generation_timestamp": datetime.now().isoformat()
        }
    
    def _generate_business_metrics_output(self, ai_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate business metrics output."""
        return {
            "kpis": ai_analysis.get('kpis', []),
            "business_metrics": ai_analysis.get('business_metrics', []),
            "data_quality_metrics": ai_analysis.get('data_quality_metrics', []),
            "generation_timestamp": datetime.now().isoformat()
        }
    
    def generate_individual_files(self, schema: DatabaseSchema, ai_analysis: Dict[str, Any]):
        """Generate individual output files for different use cases."""
        
        # 1. Complete Schema JSON
        complete_schema = self.generate_complete_schema(schema, ai_analysis)
        self._save_json_file("complete_schema.json", complete_schema)
        
        # 2. Business Summary JSON
        business_summary = self._generate_business_summary_output(ai_analysis.get('business_summary', {}))
        self._save_json_file("business_summary.json", business_summary)
        
        # 3. Data Dictionary JSON
        data_dictionary = self._generate_data_dictionary_output(ai_analysis.get('data_dictionary', {}))
        self._save_json_file("data_dictionary.json", data_dictionary)
        
        # 4. Relationships JSON
        relationships = self._generate_relationships_output(schema.relationships, ai_analysis.get('relationships', {}))
        self._save_json_file("relationships.json", relationships)
        
        # 5. Business Metrics JSON
        business_metrics = self._generate_business_metrics_output(ai_analysis.get('business_metrics', {}))
        self._save_json_file("business_metrics.json", business_metrics)
        
        # 6. ERD Description JSON
        erd_description = ai_analysis.get('erd_description', {})
        self._save_json_file("erd_description.json", erd_description)
        
        # 7. Metadata JSON
        metadata = {
            "version": "1.0.0",
            "scan_timestamp": schema.scan_timestamp.isoformat(),
            "database_name": schema.database_name,
            "database_type": schema.database_type,
            "schema_name": schema.schema_name,
            "total_tables": schema.total_tables,
            "total_columns": schema.total_columns,
            "total_relationships": schema.total_relationships,
            "scan_duration_seconds": schema.scan_duration_seconds,
            "ai_analysis_timestamp": datetime.now().isoformat(),
            "generator_version": "1.0.0",
            "output_directory": self.output_directory,
            "files_generated": [
                "complete_schema.json",
                "business_summary.json",
                "data_dictionary.json",
                "relationships.json",
                "business_metrics.json",
                "erd_description.json",
                "metadata.json"
            ]
        }
        self._save_json_file("metadata.json", metadata)
        
        # 8. Human-readable ERD Markdown
        self._generate_erd_markdown(schema, ai_analysis)
        
        print(f"✅ Generated {len(self.file_paths)} output files in {self.output_directory}")
    
    def _save_json_file(self, filename: str, data: Dict[str, Any]):
        """Save data to a JSON file."""
        file_path = os.path.join(self.output_directory, filename)
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            print(f"💾 Saved {filename}")
        except Exception as e:
            print(f"❌ Failed to save {filename}: {e}")
    
    def _generate_erd_markdown(self, schema: DatabaseSchema, ai_analysis: Dict[str, Any]):
        """Generate human-readable ERD description in Markdown format."""
        erd_file = os.path.join(self.output_directory, "erd_description.md")
        
        try:
            with open(erd_file, 'w', encoding='utf-8') as f:
                f.write("# Entity Relationship Diagram (ERD) Description\n\n")
                f.write(f"**Database:** {schema.database_name}\n")
                f.write(f"**Schema:** {schema.schema_name}\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Business Overview
                business_summary = ai_analysis.get('business_summary', {})
                if business_summary.get('business_overview'):
                    f.write("## Business Overview\n\n")
                    f.write(f"{business_summary['business_overview']}\n\n")
                
                # Key Entities
                if business_summary.get('key_entities'):
                    f.write("## Key Business Entities\n\n")
                    for entity in business_summary['key_entities']:
                        f.write(f"### {entity.get('entity', 'Unknown')}\n")
                        f.write(f"**Description:** {entity.get('description', 'No description')}\n")
                        f.write(f"**Business Importance:** {entity.get('business_importance', 'Unknown')}\n\n")
                
                # Tables and Relationships
                f.write("## Database Tables and Relationships\n\n")
                
                for table in schema.tables:
                    f.write(f"### {table.name}\n")
                    f.write(f"**Purpose:** {table.business_purpose or 'Unknown'}\n")
                    f.write(f"**Domain:** {table.business_domain or 'Unknown'}\n")
                    f.write(f"**Columns:** {table.column_count}\n")
                    f.write(f"**Primary Keys:** {', '.join(table.primary_keys) if table.primary_keys else 'None'}\n\n")
                    
                    # Table relationships
                    table_relationships = schema.get_table_relationships(table.name)
                    if table_relationships:
                        f.write("**Relationships:**\n")
                        for rel in table_relationships:
                            if rel.source_table == table.name:
                                f.write(f"- References: {rel.target_table}.{rel.target_column}\n")
                            else:
                                f.write(f"- Referenced by: {rel.source_table}.{rel.source_column}\n")
                        f.write("\n")
                
                # Business Processes
                erd_data = ai_analysis.get('erd_description', {})
                if erd_data.get('business_processes'):
                    f.write("## Business Processes\n\n")
                    for process in erd_data['business_processes']:
                        f.write(f"### {process.get('name', 'Unknown Process')}\n")
                        f.write(f"**Description:** {process.get('description', 'No description')}\n")
                        f.write(f"**Entities Involved:** {', '.join(process.get('entities_involved', []))}\n")
                        f.write(f"**Flow:** {process.get('flow', 'Unknown')}\n\n")
                
                # Data Flow
                if erd_data.get('data_flow'):
                    f.write("## Data Flow\n\n")
                    f.write(f"{erd_data['data_flow']}\n\n")
                
                # Recommendations
                if business_summary.get('recommendations'):
                    f.write("## Recommendations\n\n")
                    for i, rec in enumerate(business_summary['recommendations'], 1):
                        f.write(f"{i}. {rec}\n")
            
            print("💾 Saved erd_description.md")
            
        except Exception as e:
            print(f"❌ Failed to generate ERD markdown: {e}")
    
    def generate_rag_ready_documents(self, schema: DatabaseSchema, ai_analysis: Dict[str, Any]) -> Dict[str, str]:
        """Generate documents specifically formatted for RAG systems."""
        
        # Generate all individual files
        self.generate_individual_files(schema, ai_analysis)
        
        # Create RAG-specific summary document
        rag_summary = {
            "schema_overview": {
                "database_name": schema.database_name,
                "total_tables": schema.total_tables,
                "total_columns": schema.total_columns,
                "total_relationships": schema.total_relationships,
                "complexity_score": self._calculate_complexity_score(schema)
            },
            "business_domains": self._extract_business_domains(schema.tables, ai_analysis),
            "key_entities": self._extract_key_entities(schema.tables, ai_analysis),
            "data_quality_insights": self._extract_data_quality_insights(schema.tables, ai_analysis),
            "business_metrics": self._extract_business_metrics(ai_analysis),
            "relationships_summary": self._extract_relationships_summary(schema.relationships, ai_analysis)
        }
        
        rag_file = os.path.join(self.output_directory, "rag_summary.json")
        try:
            with open(rag_file, 'w', encoding='utf-8') as f:
                json.dump(rag_summary, f, indent=2, ensure_ascii=False, default=str)
            print("💾 Saved rag_summary.json")
        except Exception as e:
            print(f"❌ Failed to save RAG summary: {e}")
        
        return {
            "complete_schema": os.path.join(self.output_directory, "complete_schema.json"),
            "business_summary": os.path.join(self.output_directory, "business_summary.json"),
            "data_dictionary": os.path.join(self.output_directory, "data_dictionary.json"),
            "relationships": os.path.join(self.output_directory, "relationships.json"),
            "business_metrics": os.path.join(self.output_directory, "business_metrics.json"),
            "erd_description": os.path.join(self.output_directory, "erd_description.md"),
            "rag_summary": os.path.join(self.output_directory, "rag_summary.json"),
            "metadata": os.path.join(self.output_directory, "metadata.json")
        }
    
    def _calculate_complexity_score(self, schema: DatabaseSchema) -> float:
        """Calculate schema complexity score for RAG systems."""
        if schema.total_tables == 0:
            return 0.0
        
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
    
    def _extract_business_domains(self, tables: List, ai_analysis: Dict[str, Any]) -> List[str]:
        """Extract unique business domains from tables."""
        domains = set()
        for table in tables:
            if table.business_domain:
                domains.add(table.business_domain)
        
        # Also check AI analysis results
        tables_analysis = ai_analysis.get('tables', {})
        for table_name, analysis in tables_analysis.items():
            if analysis.get('business_domain'):
                domains.add(analysis['business_domain'])
        
        return list(domains)
    
    def _extract_key_entities(self, tables: List, ai_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract key business entities for RAG systems."""
        entities = []
        
        for table in tables:
            entity = {
                "name": table.name,
                "business_purpose": table.business_purpose or "Unknown",
                "business_domain": table.business_domain or "Unknown",
                "column_count": table.column_count,
                "has_primary_key": table.has_primary_key,
                "has_indexes": table.has_indexes
            }
            entities.append(entity)
        
        return entities
    
    def _extract_data_quality_insights(self, tables: List, ai_analysis: Dict[str, Any]) -> List[str]:
        """Extract data quality insights for RAG systems."""
        insights = []
        
        for table in tables:
            if table.data_quality_insights:
                insights.extend(table.data_quality_insights)
        
        # Also check AI analysis results
        tables_analysis = ai_analysis.get('tables', {})
        for table_name, analysis in tables_analysis.items():
            if analysis.get('data_quality_insights'):
                insights.extend(analysis['data_quality_insights'])
        
        return list(set(insights))  # Remove duplicates
    
    def _extract_business_metrics(self, ai_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Extract business metrics for RAG systems."""
        return ai_analysis.get('business_metrics', {})
    
    def _extract_relationships_summary(self, relationships: List, ai_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract relationships summary for RAG systems."""
        summary = []
        
        for rel in relationships:
            rel_analysis = ai_analysis.get('relationships', {}).get(rel.constraint_name, {})
            
            summary_item = {
                "source": f"{rel.source_table}.{rel.source_column}",
                "target": f"{rel.target_table}.{rel.target_column}",
                "business_process": rel.business_process or rel_analysis.get('business_process', 'Unknown'),
                "impact_level": rel.impact_level or rel_analysis.get('impact_level', 'Medium')
            }
            summary.append(summary_item)
        
        return summary
