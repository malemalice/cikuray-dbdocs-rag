"""
Prompt templates for AI-powered schema analysis.
"""

from typing import List, Dict, Any
from ..models.schema import Table, Column, Relationship


class PromptTemplates:
    """Collection of prompt templates for different analysis types."""
    
    @staticmethod
    def table_analysis_prompt(table: Table) -> str:
        """Generate prompt for table analysis."""
        columns_info = []
        for col in table.columns:
            nullable = "NULL" if col.is_nullable else "NOT NULL"
            default = f" DEFAULT {col.column_default}" if col.column_default else ""
            columns_info.append(f"- {col.name}: {col.data_type} {nullable}{default}")
        
        columns_text = "\n".join(columns_info)
        primary_keys_text = ", ".join(table.primary_keys) if table.primary_keys else "None"
        indexes_text = ", ".join(table.indexes) if table.indexes else "None"
        
        return f"""
Analyze the following database table and provide business context:

Table Name: {table.name}
Schema: {table.schema}
Columns:
{columns_text}
Primary Keys: {primary_keys_text}
Indexes: {indexes_text}

Please provide:
1. Business Purpose: What business function does this table serve?
2. Business Domain: Which business area does this table belong to?
3. Usage Patterns: How is this table typically used?
4. Data Quality Insights: Any potential data quality issues?
5. Confidence Score: How confident are you in this analysis (0-1)?

Format your response as JSON with these exact field names:
{{
    "business_purpose": "string",
    "business_domain": "string", 
    "usage_patterns": ["string"],
    "data_quality_insights": ["string"],
    "confidence_score": 0.95
}}

Focus on business meaning, not technical details. Be concise and practical.
"""
    
    @staticmethod
    def column_analysis_prompt(column: Column, table_context: str) -> str:
        """Generate prompt for column analysis."""
        default_value = f" DEFAULT {column.column_default}" if column.column_default else ""
        nullable = "NULL" if column.is_nullable else "NOT NULL"
        
        return f"""
Analyze the following database column in the context of its table:

Table: {table_context}
Column: {column.name}
Data Type: {column.data_type}
Nullable: {nullable}
Default: {default_value}
Position: {column.ordinal_position}

Please provide:
1. Business Meaning: What does this column represent in business terms?
2. Data Quality Score: Rate data quality from 0-1
3. Business Metrics: What business metrics could this column support?
4. Validation Rules: What validation rules should apply?

Format your response as JSON with these exact field names:
{{
    "business_meaning": "string",
    "data_quality_score": 0.85,
    "business_metrics": ["string"],
    "validation_rules": ["string"]
}}

Focus on business meaning and data quality insights. Be concise and practical.
"""
    
    @staticmethod
    def relationship_analysis_prompt(relationship: Relationship) -> str:
        """Generate prompt for relationship analysis."""
        return f"""
Analyze the following database relationship:

Source Table: {relationship.source_table} ({relationship.source_column})
Target Table: {relationship.target_table} ({relationship.target_column})
Constraint: {relationship.constraint_name}

Please provide:
1. Business Process: What business process does this relationship represent?
2. Data Flow: How does data flow between these tables?
3. Impact Level: High/Medium/Low business impact
4. Business Rules: What business rules govern this relationship?

Format your response as JSON with these exact field names:
{{
    "business_process": "string",
    "data_flow": "string",
    "impact_level": "string",
    "business_rules": ["string"]
}}

Focus on business processes and data flow. Be concise and practical.
"""
    
    @staticmethod
    def business_metrics_prompt(tables: List[Table]) -> str:
        """Generate prompt for business metrics identification."""
        table_summaries = []
        for table in tables:
            table_summaries.append(f"- {table.name}: {len(table.columns)} columns, {len(table.primary_keys)} PKs")
        
        tables_text = "\n".join(table_summaries)
        
        return f"""
Based on the following database schema, identify potential business metrics and KPIs:

Tables:
{tables_text}

Please identify:
1. Key Performance Indicators (KPIs) that could be derived
2. Business metrics for different business areas
3. Data quality metrics
4. Operational metrics

Format your response as JSON with these exact field names:
{{
    "kpis": [
        {{
            "name": "string",
            "description": "string",
            "tables_involved": ["string"],
            "calculation": "string"
        }}
    ],
    "business_metrics": [
        {{
            "name": "string",
            "category": "string",
            "tables_involved": ["string"],
            "description": "string"
        }}
    ],
    "data_quality_metrics": [
        {{
            "name": "string",
            "description": "string",
            "tables_involved": ["string"]
        }}
    ]
}}

Focus on practical, measurable business metrics that provide value.
"""
    
    @staticmethod
    def erd_generation_prompt(tables: List[Table], relationships: List[Relationship]) -> str:
        """Generate prompt for ERD description generation."""
        table_info = []
        for table in tables:
            columns = [col.name for col in table.columns[:5]]  # First 5 columns
            if len(table.columns) > 5:
                columns.append("...")
            table_info.append(f"- {table.name}: {', '.join(columns)}")
        
        relationship_info = []
        for rel in relationships:
            relationship_info.append(f"- {rel.source_table}.{rel.source_column} → {rel.target_table}.{rel.target_column}")
        
        tables_text = "\n".join(table_info)
        relationships_text = "\n".join(relationship_info)
        
        return f"""
Generate an Entity Relationship Diagram (ERD) description for the following database schema:

Tables:
{tables_text}

Relationships:
{relationships_text}

Please provide:
1. Entity descriptions for each major table
2. Relationship descriptions between entities
3. Business process flow description
4. Data flow patterns
5. Key business entities and their attributes

Format your response as JSON with these exact field names:
{{
    "entities": [
        {{
            "name": "string",
            "description": "string",
            "attributes": ["string"],
            "business_importance": "High/Medium/Low"
        }}
    ],
    "relationships": [
        {{
            "from_entity": "string",
            "to_entity": "string",
            "description": "string",
            "cardinality": "string"
        }}
    ],
    "business_processes": [
        {{
            "name": "string",
            "description": "string",
            "entities_involved": ["string"],
            "flow": "string"
        }}
    ],
    "data_flow": "string"
}}

Focus on business understanding and data relationships.
"""
    
    @staticmethod
    def data_dictionary_prompt(tables: List[Table]) -> str:
        """Generate prompt for data dictionary generation."""
        table_details = []
        for table in tables:
            columns_detail = []
            for col in table.columns:
                nullable = "NULL" if col.is_nullable else "NOT NULL"
                default = f" DEFAULT {col.column_default}" if col.column_default else ""
                columns_detail.append(f"  - {col.name}: {col.data_type} {nullable}{default}")
            
            table_details.append(f"{table.name}:\n" + "\n".join(columns_detail))
        
        tables_text = "\n\n".join(table_details)
        
        return f"""
Generate a comprehensive data dictionary for the following database schema:

{tables_text}

Please provide:
1. Business definitions for each table
2. Business definitions for each column
3. Data quality considerations
4. Business rules and constraints
5. Standard terminology and definitions

Format your response as JSON with these exact field names:
{{
    "table_definitions": [
        {{
            "table_name": "string",
            "business_definition": "string",
            "business_owner": "string",
            "data_steward": "string"
        }}
    ],
    "column_definitions": [
        {{
            "table_name": "string",
            "column_name": "string",
            "business_definition": "string",
            "business_examples": ["string"],
            "data_quality_rules": ["string"]
        }}
    ],
    "business_terms": [
        {{
            "term": "string",
            "definition": "string",
            "related_tables": ["string"]
        }}
    ],
    "data_quality_insights": [
        {{
            "area": "string",
            "insight": "string",
            "recommendation": "string"
        }}
    ]
}}

Focus on business understanding and clear definitions for non-technical users.
"""
    
    @staticmethod
    def schema_summary_prompt(schema_summary: Dict[str, Any]) -> str:
        """Generate prompt for overall schema summary."""
        return f"""
Based on the following database schema summary, provide a comprehensive business overview:

Schema Summary:
- Total Tables: {schema_summary.get('total_tables', 0)}
- Total Columns: {schema_summary.get('total_columns', 0)}
- Total Relationships: {schema_summary.get('total_relationships', 0)}
- Complexity Score: {schema_summary.get('complexity_score', 0):.2f}

Please provide:
1. High-level business overview
2. Primary business domains represented
3. Key business entities and their relationships
4. Data quality assessment
5. Recommendations for business users

Format your response as JSON with these exact field names:
{{
    "business_overview": "string",
    "primary_domains": ["string"],
    "key_entities": [
        {{
            "entity": "string",
            "description": "string",
            "business_importance": "string"
        }}
    ],
    "data_quality_assessment": "string",
    "recommendations": ["string"]
}}

Focus on business value and actionable insights.
""" 
