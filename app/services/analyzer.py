"""
AI analysis orchestration service for schema analysis.
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from ..models.schema import DatabaseSchema, Table, Column, Relationship
from ..ai.gemini import GeminiClient
from ..config import Config


class SchemaAnalyzerService:
    """Service for orchestrating AI-powered schema analysis."""
    
    def __init__(self, config: Config):
        """Initialize the analyzer service."""
        self.config = config
        self.gemini_client = GeminiClient(config.gemini)
        self.analysis_results = {}
        self.progress_callback = None
    
    def set_progress_callback(self, callback):
        """Set a callback function for progress updates."""
        self.progress_callback = callback
    
    def _update_progress(self, current: int, total: int, message: str):
        """Update progress if callback is set."""
        if self.progress_callback:
            self.progress_callback(current, total, message)
        else:
            print(f"Progress: {current}/{total} - {message}")
    
    def analyze_schema(self, schema: DatabaseSchema) -> Dict[str, Any]:
        """Analyze the complete database schema using AI."""
        start_time = time.time()
        
        try:
            print("🤖 Starting AI-powered schema analysis...")
            print(f"📊 Analyzing {schema.total_tables} tables, {schema.total_columns} columns, {schema.total_relationships} relationships")
            
            # Initialize analysis results
            self.analysis_results = {
                'tables': {},
                'columns': {},
                'relationships': {},
                'business_summary': {},
                'data_dictionary': {},
                'erd_description': {},
                'business_metrics': {},
                'analysis_metadata': {
                    'start_time': start_time,
                    'total_items': schema.total_tables + schema.total_columns + schema.total_relationships,
                    'completed_items': 0
                }
            }
            
            # Analyze tables
            print("📋 Analyzing tables...")
            self._analyze_tables(schema.tables)
            
            # Analyze columns
            print("📊 Analyzing columns...")
            self._analyze_columns(schema.tables)
            
            # Analyze relationships
            print("🔗 Analyzing relationships...")
            self._analyze_relationships(schema.relationships)
            
            # Generate business summary
            print("📈 Generating business summary...")
            self._generate_business_summary(schema)
            
            # Generate data dictionary
            print("📚 Generating data dictionary...")
            self._generate_data_dictionary(schema)
            
            # Generate ERD description
            print("🏗️ Generating ERD description...")
            self._generate_erd_description(schema)
            
            # Generate business metrics
            print("📊 Generating business metrics...")
            self._generate_business_metrics(schema)
            
            # Calculate analysis duration
            analysis_duration = time.time() - start_time
            self.analysis_results['analysis_metadata']['end_time'] = time.time()
            self.analysis_results['analysis_metadata']['duration_seconds'] = analysis_duration
            
            print(f"✅ AI analysis completed in {analysis_duration:.2f} seconds")
            
            return self.analysis_results
            
        except Exception as e:
            analysis_duration = time.time() - start_time
            print(f"❌ AI analysis failed after {analysis_duration:.2f} seconds: {e}")
            raise
    
    def _analyze_tables(self, tables: List[Table]):
        """Analyze all tables using AI."""
        total_tables = len(tables)
        
        for i, table in enumerate(tables):
            try:
                self._update_progress(
                    self.analysis_results['analysis_metadata']['completed_items'],
                    self.analysis_results['analysis_metadata']['total_items'],
                    f"Analyzing table: {table.name}"
                )
                
                # Analyze table
                table_analysis = self.gemini_client.analyze_table(table)
                self.analysis_results['tables'][table.name] = table_analysis
                
                # Update table with AI analysis
                table.business_purpose = table_analysis.get('business_purpose')
                table.business_domain = table_analysis.get('business_domain')
                table.usage_patterns = table_analysis.get('usage_patterns', [])
                table.data_quality_insights = table_analysis.get('data_quality_insights', [])
                table.confidence_score = table_analysis.get('confidence_score', 0.5)
                
                self.analysis_results['analysis_metadata']['completed_items'] += 1
                
            except Exception as e:
                print(f"Warning: Failed to analyze table {table.name}: {e}")
                # Use default analysis
                self.analysis_results['tables'][table.name] = self._get_default_table_analysis()
                self.analysis_results['analysis_metadata']['completed_items'] += 1
    
    def _analyze_columns(self, tables: List[Table]):
        """Analyze all columns using AI."""
        total_columns = sum(len(table.columns) for table in tables)
        completed_columns = 0
        
        for table in tables:
            table_context = f"{table.name} - {table.business_purpose or 'Unknown purpose'}"
            
            for column in table.columns:
                try:
                    self._update_progress(
                        self.analysis_results['analysis_metadata']['completed_items'],
                        self.analysis_results['analysis_metadata']['total_items'],
                        f"Analyzing column: {table.name}.{column.name}"
                    )
                    
                    # Analyze column
                    column_analysis = self.gemini_client.analyze_column(column, table_context)
                    self.analysis_results['columns'][f"{table.name}.{column.name}"] = column_analysis
                    
                    # Update column with AI analysis
                    column.business_meaning = column_analysis.get('business_meaning')
                    column.data_quality_score = column_analysis.get('data_quality_score', 0.5)
                    column.business_metrics = column_analysis.get('business_metrics', [])
                    column.validation_rules = column_analysis.get('validation_rules', [])
                    
                    self.analysis_results['analysis_metadata']['completed_items'] += 1
                    completed_columns += 1
                    
                except Exception as e:
                    print(f"Warning: Failed to analyze column {table.name}.{column.name}: {e}")
                    # Use default analysis
                    self.analysis_results['columns'][f"{table.name}.{column.name}"] = self._get_default_column_analysis()
                    self.analysis_results['analysis_metadata']['completed_items'] += 1
                    completed_columns += 1
    
    def _analyze_relationships(self, relationships: List[Relationship]):
        """Analyze all relationships using AI."""
        for relationship in relationships:
            try:
                self._update_progress(
                    self.analysis_results['analysis_metadata']['completed_items'],
                    self.analysis_results['analysis_metadata']['total_items'],
                    f"Analyzing relationship: {relationship.source_table} → {relationship.target_table}"
                )
                
                # Analyze relationship
                relationship_analysis = self.gemini_client.analyze_relationship(relationship)
                self.analysis_results['relationships'][relationship.constraint_name] = relationship_analysis
                
                # Update relationship with AI analysis
                relationship.business_process = relationship_analysis.get('business_process')
                relationship.data_flow_description = relationship_analysis.get('data_flow')
                relationship.impact_level = relationship_analysis.get('impact_level')
                relationship.business_rules = relationship_analysis.get('business_rules', [])
                
                self.analysis_results['analysis_metadata']['completed_items'] += 1
                
            except Exception as e:
                print(f"Warning: Failed to analyze relationship {relationship.constraint_name}: {e}")
                # Use default analysis
                self.analysis_results['relationships'][relationship.constraint_name] = self._get_default_relationship_analysis()
                self.analysis_results['analysis_metadata']['completed_items'] += 1
    
    def _generate_business_summary(self, schema: DatabaseSchema):
        """Generate business summary using AI."""
        try:
            # Create schema summary for AI analysis
            schema_summary = {
                'total_tables': schema.total_tables,
                'total_columns': schema.total_columns,
                'total_relationships': schema.total_relationships,
                'complexity_score': self._calculate_complexity_score(schema)
            }
            
            # Use prompt template for business summary
            from ..ai.prompts import PromptTemplates
            prompt = PromptTemplates.schema_summary_prompt(schema_summary)
            
            # Get AI analysis
            response = self.gemini_client._make_request_sync(prompt)
            business_summary = self.gemini_client._parse_table_analysis(response)  # Reuse parsing logic
            
            self.analysis_results['business_summary'] = business_summary
            
        except Exception as e:
            print(f"Warning: Failed to generate business summary: {e}")
            self.analysis_results['business_summary'] = self._get_default_business_summary()
    
    def _generate_data_dictionary(self, schema: DatabaseSchema):
        """Generate data dictionary using AI."""
        try:
            # Use prompt template for data dictionary
            from ..ai.prompts import PromptTemplates
            prompt = PromptTemplates.data_dictionary_prompt(schema.tables)
            
            # Get AI analysis
            response = self.gemini_client._make_request_sync(prompt)
            data_dictionary = self.gemini_client._parse_table_analysis(response)  # Reuse parsing logic
            
            self.analysis_results['data_dictionary'] = data_dictionary
            
        except Exception as e:
            print(f"Warning: Failed to generate data dictionary: {e}")
            self.analysis_results['data_dictionary'] = self._get_default_data_dictionary()
    
    def _generate_erd_description(self, schema: DatabaseSchema):
        """Generate ERD description using AI."""
        try:
            # Use prompt template for ERD description
            from ..ai.prompts import PromptTemplates
            prompt = PromptTemplates.erd_generation_prompt(schema.tables, schema.relationships)
            
            # Get AI analysis
            response = self.gemini_client._make_request_sync(prompt)
            erd_description = self.gemini_client._parse_table_analysis(response)  # Reuse parsing logic
            
            self.analysis_results['erd_description'] = erd_description
            
        except Exception as e:
            print(f"Warning: Failed to generate ERD description: {e}")
            self.analysis_results['erd_description'] = self._get_default_erd_description()
    
    def _generate_business_metrics(self, schema: DatabaseSchema):
        """Generate business metrics using AI."""
        try:
            # Use prompt template for business metrics
            from ..ai.prompts import PromptTemplates
            prompt = PromptTemplates.business_metrics_prompt(schema.tables)
            
            # Get AI analysis
            response = self.gemini_client._make_request_sync(prompt)
            business_metrics = self.gemini_client._parse_table_analysis(response)  # Reuse parsing logic
            
            self.analysis_results['business_metrics'] = business_metrics
            
        except Exception as e:
            print(f"Warning: Failed to generate business metrics: {e}")
            self.analysis_results['business_metrics'] = self._get_default_business_metrics()
    
    def _calculate_complexity_score(self, schema: DatabaseSchema) -> float:
        """Calculate schema complexity score."""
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
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get a summary of the analysis results."""
        if not self.analysis_results:
            return {}
        
        return {
            'total_tables_analyzed': len(self.analysis_results.get('tables', {})),
            'total_columns_analyzed': len(self.analysis_results.get('columns', {})),
            'total_relationships_analyzed': len(self.analysis_results.get('relationships', {})),
            'analysis_duration': self.analysis_results.get('analysis_metadata', {}).get('duration_seconds', 0),
            'api_usage_stats': self.gemini_client.get_api_usage_stats()
        }
    
    def _get_default_table_analysis(self) -> Dict[str, Any]:
        """Get default table analysis when AI analysis fails."""
        return {
            'business_purpose': 'Unknown business purpose',
            'business_domain': 'Unknown domain',
            'usage_patterns': ['Unknown usage patterns'],
            'data_quality_insights': ['No data quality insights available'],
            'confidence_score': 0.5
        }
    
    def _get_default_column_analysis(self) -> Dict[str, Any]:
        """Get default column analysis when AI analysis fails."""
        return {
            'business_meaning': 'Unknown business meaning',
            'data_quality_score': 0.5,
            'business_metrics': ['No business metrics identified'],
            'validation_rules': ['No validation rules identified']
        }
    
    def _get_default_relationship_analysis(self) -> Dict[str, Any]:
        """Get default relationship analysis when AI analysis fails."""
        return {
            'business_process': 'Unknown business process',
            'data_flow': 'Unknown data flow',
            'impact_level': 'Medium',
            'business_rules': ['No business rules identified']
        }
    
    def _get_default_business_summary(self) -> Dict[str, Any]:
        """Get default business summary when AI analysis fails."""
        return {
            'business_overview': 'Unable to generate business overview',
            'primary_domains': ['Unknown domains'],
            'key_entities': [],
            'data_quality_assessment': 'Unable to assess data quality',
            'recommendations': ['Unable to provide recommendations']
        }
    
    def _get_default_data_dictionary(self) -> Dict[str, Any]:
        """Get default data dictionary when AI analysis fails."""
        return {
            'table_definitions': [],
            'column_definitions': [],
            'business_terms': [],
            'data_quality_insights': []
        }
    
    def _get_default_erd_description(self) -> Dict[str, Any]:
        """Get default ERD description when AI analysis fails."""
        return {
            'entities': [],
            'relationships': [],
            'business_processes': [],
            'data_flow': 'Unable to describe data flow'
        }
    
    def _get_default_business_metrics(self) -> Dict[str, Any]:
        """Get default business metrics when AI analysis fails."""
        return {
            'kpis': [],
            'business_metrics': [],
            'data_quality_metrics': []
        }
