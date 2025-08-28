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
    
    def _calculate_optimal_strategy(self, total_tables: int, total_columns: int) -> dict:
        """Calculate optimal analysis strategy based on actual model token limits."""
        print(f"🧮 Calculating token-aware strategy...")
        
        # Get actual token limits from config
        token_limits = self.config.gemini.token_limits
        safe_input_limit = token_limits["safe_input"]
        model_name = self.config.gemini.model
        
        print(f"   - Model: {model_name}")
        print(f"   - Input token limit: {token_limits['input']:,}")
        print(f"   - Safe input limit: {safe_input_limit:,}")
        
        # More accurate token estimation
        avg_columns_per_table = total_columns / total_tables
        print(f"   - Average columns per table: {avg_columns_per_table:.1f}")
        
        # Estimate tokens per table more accurately
        # Base tokens: table name + metadata + structure
        base_tokens_per_table = 50
        
        # Column tokens: name + type + constraints + formatting
        column_tokens_per_column = 15
        
        # Calculate total estimated tokens
        estimated_tokens = total_tables * (base_tokens_per_table + (avg_columns_per_table * column_tokens_per_column))
        
        print(f"   - Estimated total tokens: {estimated_tokens:,.0f}")
        print(f"   - Tokens per table: {estimated_tokens / total_tables:.0f}")
        
        # Determine strategy based on actual token limits
        if estimated_tokens <= safe_input_limit:
            strategy = {
                'strategy': 'whole_schema',
                'batch_size': total_tables,
                'description': f'Analyzing entire schema in one call (under {safe_input_limit:,} token limit)',
                'estimated_tokens': estimated_tokens,
                'token_limit': safe_input_limit
            }
            print(f"   ✅ Strategy: Whole schema analysis")
            
        elif estimated_tokens <= safe_input_limit * 2:
            # Use domain-based chunking
            optimal_chunk_size = self._calculate_optimal_chunk_size(total_tables, total_columns, safe_input_limit)
            strategy = {
                'strategy': 'domain_chunks',
                'batch_size': optimal_chunk_size,
                'description': f'Domain-based chunking (~{total_tables // optimal_chunk_size} chunks)',
                'estimated_tokens': estimated_tokens,
                'token_limit': safe_input_limit
            }
            print(f"   ✅ Strategy: Domain-based chunking")
            
        else:
            # Use smart batching with token-aware sizing
            optimal_batch_size = self._calculate_token_aware_batch_size(total_tables, total_columns, safe_input_limit)
            strategy = {
                'strategy': 'smart_batches',
                'batch_size': optimal_batch_size,
                'description': f'Token-aware batching ({optimal_batch_size} tables per batch)',
                'estimated_tokens': estimated_tokens,
                'token_limit': safe_input_limit
            }
            print(f"   ⚠️  Strategy: Smart batching (large schema)")
        
        print(f"   📊 Final strategy: {strategy['description']}")
        return strategy
    
    def _calculate_optimal_chunk_size(self, total_tables: int, total_columns: int, token_limit: int) -> int:
        """Calculate optimal chunk size for domain-based analysis."""
        # Estimate tokens per table
        avg_columns_per_table = total_columns / total_tables
        tokens_per_table = 50 + (avg_columns_per_table * 15)
        
        # Calculate how many tables we can fit in one chunk
        tables_per_chunk = int(token_limit / tokens_per_table)
        
        # Ensure reasonable chunk sizes
        min_chunk_size = 20
        max_chunk_size = 100
        
        chunk_size = max(min_chunk_size, min(max_chunk_size, tables_per_chunk))
        
        print(f"   🔧 Domain chunk calculation:")
        print(f"      - Tokens per table: {tokens_per_table:.0f}")
        print(f"      - Tables per chunk: {tables_per_chunk}")
        print(f"      - Final chunk size: {chunk_size}")
        
        return chunk_size
    
    def _calculate_token_aware_batch_size(self, total_tables: int, total_columns: int, token_limit: int) -> int:
        """Calculate batch size that fits within token limits."""
        # Estimate tokens per table
        avg_columns_per_table = total_columns / total_tables
        tokens_per_table = 50 + (avg_columns_per_table * 15)
        
        # Calculate how many tables we can fit in one batch
        tables_per_batch = int(token_limit / tokens_per_table)
        
        # Ensure reasonable batch sizes
        min_batch_size = 10
        max_batch_size = 50
        
        batch_size = max(min_batch_size, min(max_batch_size, tables_per_batch))
        
        print(f"   🔧 Token-aware batch calculation:")
        print(f"      - Tokens per table: {tokens_per_table:.0f}")
        print(f"      - Tables per batch: {tables_per_batch}")
        print(f"      - Final batch size: {batch_size}")
        
        return batch_size
    
    def analyze_schema(self, schema: DatabaseSchema) -> Dict[str, Any]:
        """Analyze the complete database schema using AI."""
        start_time = time.time()
        
        try:
            print("🤖 Starting AI-powered schema analysis...")
            print(f"📊 Analyzing {schema.total_tables} tables, {schema.total_columns} columns, {schema.total_relationships} relationships")
            
            # Calculate optimal analysis strategy
            print(f"🔍 Calculating optimal analysis strategy...")
            print(f"   - Total tables: {schema.total_tables}")
            print(f"   - Total columns: {schema.total_columns}")
            print(f"   - Total relationships: {schema.total_relationships}")
            
            strategy = self._calculate_optimal_strategy(schema.total_tables, schema.total_columns)
            print(f"🎯 Strategy: {strategy['description']}")
            print(f"   - Strategy type: {strategy['strategy']}")
            print(f"   - Batch size: {strategy['batch_size']}")
            print(f"   - Estimated tokens: {strategy.get('estimated_tokens', 'Unknown')}")
            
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
                    'total_tables': schema.total_tables,
                    'completed_tables': 0,
                    'strategy': strategy['strategy'],
                    'batch_size': strategy['batch_size']
                }
            }
            
            # Analyze tables (includes columns and relationships in batch)
            print("📋 Analyzing tables with batch processing...")
            self._analyze_tables(schema.tables)
            
            # Analyze relationships in batch
            print("🔗 Analyzing relationships...")
            self._analyze_relationships_batch(schema.relationships)
            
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
        """Analyze all tables using the optimal strategy."""
        total_tables = len(tables)
        strategy = self.analysis_results['analysis_metadata']['strategy']
        batch_size = self.analysis_results['analysis_metadata']['batch_size']
        
        if strategy == 'whole_schema':
            print(f"🌟 Analyzing entire schema ({total_tables} tables) in one call for maximum context!")
            self._analyze_whole_schema(tables)
        elif strategy == 'domain_chunks':
            print(f"🎯 Using domain-based chunking: ~{batch_size} tables per domain chunk")
            self._analyze_domain_chunks(tables, batch_size)
        else:  # smart_batches
            print(f"📦 Using smart batches: {batch_size} tables per batch")
            self._analyze_smart_batches(tables, batch_size)

    def _analyze_whole_schema(self, tables: List[Table]):
        """Analyze the entire schema in one API call."""
        try:
            self._update_progress(0, len(tables), "Analyzing entire schema in one call...")
            
            # Use the new whole schema analysis method
            schema_analysis = self.gemini_client.analyze_whole_schema(tables)
            
            # Process results for all tables
            for table in tables:
                table_analysis = schema_analysis.get(table.name, self._get_default_table_analysis())
                self.analysis_results['tables'][table.name] = table_analysis
                
                # Update table with AI analysis
                table.business_purpose = table_analysis.get('business_purpose')
                table.business_domain = table_analysis.get('business_domain')
                table.usage_patterns = table_analysis.get('usage_patterns', [])
                table.data_quality_insights = table_analysis.get('data_quality_insights', [])
                table.confidence_score = table_analysis.get('confidence_score', 0.5)
            
            self.analysis_results['analysis_metadata']['completed_tables'] = len(tables)
            print("✅ Whole schema analysis completed!")
            
        except Exception as e:
            print(f"❌ Whole schema analysis failed: {e}")
            print("🔄 Falling back to smart batching...")
            self._analyze_smart_batches(tables, 30)

    def _analyze_domain_chunks(self, tables: List[Table], chunk_size: int):
        """Analyze tables in domain-based chunks."""
        # Group tables by likely domain based on naming patterns
        domain_groups = self._group_tables_by_domain(tables)
        
        for domain, domain_tables in domain_groups.items():
            print(f"🎯 Analyzing {domain} domain ({len(domain_tables)} tables)...")
            
            # Process domain in chunks if needed
            for chunk_start in range(0, len(domain_tables), chunk_size):
                chunk_end = min(chunk_start + chunk_size, len(domain_tables))
                chunk_tables = domain_tables[chunk_start:chunk_end]
                
                try:
                    batch_analysis = self.gemini_client.analyze_table_batch(chunk_tables)
                    
                    for table in chunk_tables:
                        table_analysis = batch_analysis.get(table.name, self._get_default_table_analysis())
                        self.analysis_results['tables'][table.name] = table_analysis
                        
                        # Update table with AI analysis
                        table.business_purpose = table_analysis.get('business_purpose')
                        table.business_domain = table_analysis.get('business_domain', domain)
                        table.usage_patterns = table_analysis.get('usage_patterns', [])
                        table.data_quality_insights = table_analysis.get('data_quality_insights', [])
                        table.confidence_score = table_analysis.get('confidence_score', 0.5)
                    
                except Exception as e:
                    print(f"Warning: Failed to analyze {domain} chunk: {e}")
                    for table in chunk_tables:
                        self.analysis_results['tables'][table.name] = self._get_default_table_analysis()
            
            self.analysis_results['analysis_metadata']['completed_tables'] += len(domain_tables)

    def _analyze_smart_batches(self, tables: List[Table], batch_size: int):
        """Analyze tables in smart batches with dynamic size adjustment."""
        total_tables = len(tables)
        current_batch_size = batch_size
        
        print(f"🔢 Starting with batch size: {current_batch_size}")
        print(f"🔢 Estimated total batches: {(total_tables + current_batch_size - 1) // current_batch_size}")
        
        # Process tables in batches
        batch_start = 0
        batch_num = 1
        
        while batch_start < total_tables:
            batch_end = min(batch_start + current_batch_size, total_tables)
            batch_tables = tables[batch_start:batch_end]
            
            try:
                self._update_progress(
                    batch_start,
                    total_tables,
                    f"Analyzing batch {batch_num} ({len(batch_tables)} tables, size: {current_batch_size})"
                )
                
                print(f"📦 Processing batch {batch_num}: tables {batch_start + 1}-{batch_end} of {total_tables}")
                
                batch_analysis = self.gemini_client.analyze_table_batch(batch_tables)
                
                for table in batch_tables:
                    table_analysis = batch_analysis.get(table.name, self._get_default_table_analysis())
                    self.analysis_results['tables'][table.name] = table_analysis
                    
                    # Update table with AI analysis
                    table.business_purpose = table_analysis.get('business_purpose')
                    table.business_domain = table_analysis.get('business_domain')
                    table.usage_patterns = table_analysis.get('usage_patterns', [])
                    table.data_quality_insights = table_analysis.get('data_quality_insights', [])
                    table.confidence_score = table_analysis.get('confidence_score', 0.5)
                
                self.analysis_results['analysis_metadata']['completed_tables'] = batch_end
                print(f"✅ Batch {batch_num} completed successfully")
                
                # Move to next batch
                batch_start = batch_end
                batch_num += 1
                
            except Exception as e:
                print(f"❌ Failed to analyze batch {batch_num}: {e}")
                
                # Check if it's a token limit error
                if "context too long" in str(e).lower() or "exceeds safe token limit" in str(e).lower():
                    # Reduce batch size and retry this batch
                    new_batch_size = max(5, current_batch_size // 2)
                    print(f"🔄 Reducing batch size from {current_batch_size} to {new_batch_size} due to token limit")
                    current_batch_size = new_batch_size
                    
                    # Don't advance batch_start, retry with smaller size
                    continue
                else:
                    # Other error, use default analysis and continue
                    print(f"⚠️  Using default analysis for failed batch")
                    for table in batch_tables:
                        self.analysis_results['tables'][table.name] = self._get_default_table_analysis()
                    
                    self.analysis_results['analysis_metadata']['completed_tables'] = batch_end
                    batch_start = batch_end
                    batch_num += 1

    def _group_tables_by_domain(self, tables: List[Table]) -> Dict[str, List[Table]]:
        """Group tables by likely business domain based on naming patterns."""
        domains = {
            'Accounting': [],
            'Sales': [],
            'HR': [], 
            'Inventory': [],
            'CRM': [],
            'System': [],
            'Other': []
        }
        
        for table in tables:
            name_lower = table.name.lower()
            
            if any(keyword in name_lower for keyword in ['account', 'finance', 'payment', 'invoice', 'budget']):
                domains['Accounting'].append(table)
            elif any(keyword in name_lower for keyword in ['sale', 'order', 'customer', 'purchase']):
                domains['Sales'].append(table)
            elif any(keyword in name_lower for keyword in ['employee', 'staff', 'hr', 'payroll', 'department']):
                domains['HR'].append(table)
            elif any(keyword in name_lower for keyword in ['product', 'inventory', 'stock', 'warehouse', 'item']):
                domains['Inventory'].append(table)
            elif any(keyword in name_lower for keyword in ['lead', 'contact', 'opportunity', 'campaign']):
                domains['CRM'].append(table)
            elif any(keyword in name_lower for keyword in ['config', 'setting', 'log', 'audit', 'system']):
                domains['System'].append(table)
            else:
                domains['Other'].append(table)
        
        # Remove empty domains
        return {domain: tables for domain, tables in domains.items() if tables}
    
    def _analyze_relationships_batch(self, relationships: List[Relationship]):
        """Analyze relationships in batches for efficiency."""
        if not relationships:
            print("📊 No relationships to analyze")
            return
            
        # Group relationships into reasonable batches (50 per batch)
        batch_size = 50
        total_relationships = len(relationships)
        
        print(f"🔗 Analyzing {total_relationships} relationships in batches of {batch_size}")
        
        for batch_start in range(0, total_relationships, batch_size):
            batch_end = min(batch_start + batch_size, total_relationships)
            batch_relationships = relationships[batch_start:batch_end]
            batch_num = (batch_start // batch_size) + 1
            total_batches = (total_relationships + batch_size - 1) // batch_size
            
            try:
                print(f"🔗 Analyzing relationship batch {batch_num}/{total_batches} ({len(batch_relationships)} relationships)")
                
                # Analyze batch of relationships
                batch_analysis = self.gemini_client.analyze_relationship_batch(batch_relationships)
                
                # Process batch results
                for relationship in batch_relationships:
                    rel_key = f"{relationship.source_table}_{relationship.target_table}_{relationship.source_column}"
                    relationship_analysis = batch_analysis.get(rel_key, self._get_default_relationship_analysis())
                    self.analysis_results['relationships'][relationship.constraint_name] = relationship_analysis
                
            except Exception as e:
                print(f"Warning: Failed to analyze relationship batch {batch_num}: {e}")
                # Use default analysis for all relationships in this batch
                for relationship in batch_relationships:
                    self.analysis_results['relationships'][relationship.constraint_name] = self._get_default_relationship_analysis()
    

    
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
