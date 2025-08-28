"""
Gemini API client for AI-powered schema analysis.
"""

import asyncio
import json
import time
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import google.generativeai as genai
from ..models.schema import Table, Column, Relationship
from ..config import GeminiConfig


@dataclass
class RateLimiter:
    """Simple rate limiter for API calls."""
    max_requests: int
    time_window: int
    requests: List[float] = None
    
    def __post_init__(self):
        if self.requests is None:
            self.requests = []
    
    def can_make_request(self) -> bool:
        """Check if a request can be made within rate limits."""
        now = time.time()
        # Remove old requests outside the time window
        self.requests = [req_time for req_time in self.requests if now - req_time < self.time_window]
        
        if len(self.requests) < self.max_requests:
            self.requests.append(now)
            return True
        return False
    
    def wait_if_needed(self):
        """Wait if rate limit is reached."""
        while not self.can_make_request():
            time.sleep(1)


class GeminiClient:
    """Client for interacting with Google's Gemini API."""
    
    def __init__(self, config: GeminiConfig):
        """Initialize Gemini client with configuration."""
        self.config = config
        genai.configure(api_key=config.api_key)
        
        # Configure model with timeout and safety settings
        generation_config = genai.types.GenerationConfig(
            temperature=0.1,  # Low temperature for consistent analysis
            top_p=0.8,
            top_k=40,
            max_output_tokens=config.token_limits["safe_output"],
            candidate_count=1
        )
        
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH", 
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            }
        ]
        
        self.model = genai.GenerativeModel(
            config.model,
            generation_config=generation_config,
            safety_settings=safety_settings
        )
        
        self.rate_limiter = RateLimiter(
            max_requests=config.rate_limit,
            time_window=config.rate_window
        )
        self.session = None
    
    def _make_request_sync(self, prompt: str, max_retries: int = 3) -> str:
        """Make a synchronous request to Gemini API with retry logic."""
        # Validate prompt length before sending
        self._validate_prompt_length(prompt)
        
        for attempt in range(max_retries):
            try:
                # Wait for rate limit if needed
                self.rate_limiter.wait_if_needed()
                
                # Log request details
                prompt_tokens = len(prompt.split()) * 1.3  # Rough token estimation
                print(f"🔌 Making Gemini API request (attempt {attempt + 1}/{max_retries})...")
                print(f"   - Prompt length: {len(prompt)} characters")
                print(f"   - Estimated tokens: {prompt_tokens:.0f}")
                print(f"   - Rate limit status: {self.rate_limiter.can_make_request()}")
                
                # Make the API call
                print(f"   - Sending request to Gemini...")
                print(f"   - Timeout: {self.config.timeout} seconds")
                
                # Simple timeout using threading (works on all platforms)
                import threading
                import time
                
                response = None
                error = None
                
                def api_call():
                    nonlocal response, error
                    try:
                        response = self.model.generate_content(prompt)
                    except Exception as e:
                        error = e
                
                # Start API call in separate thread
                thread = threading.Thread(target=api_call)
                thread.daemon = True
                thread.start()
                
                # Wait for completion or timeout
                thread.join(timeout=self.config.timeout)
                
                if thread.is_alive():
                    print(f"   ⏰ Request timed out after {self.config.timeout} seconds")
                    raise TimeoutError(f"Request timed out after {self.config.timeout} seconds")
                
                if error:
                    raise error
                
                if not response:
                    raise ValueError("No response received from API")
                
                if response.text:
                    response_tokens = len(response.text.split()) * 1.3
                    print(f"   ✅ Response received: {len(response.text)} characters (~{response_tokens:.0f} tokens)")
                    return response.text
                else:
                    print(f"   ❌ Empty response received")
                    raise ValueError("Empty response from Gemini API")
                    
            except Exception as e:
                print(f"   ❌ API request failed (attempt {attempt + 1}): {type(e).__name__}: {e}")
                print(f"   🔍 Error details: {str(e)}")
                
                # Check if it's a rate limit or API error
                if "500" in str(e) or "internal error" in str(e).lower():
                    print(f"   ⚠️  This appears to be a Gemini API server error (500)")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 10  # Progressive backoff: 10s, 20s, 30s
                        print(f"   💡 Waiting {wait_time} seconds before retry...")
                        import time
                        time.sleep(wait_time)
                    else:
                        print(f"   💡 Recommendation: Wait a few minutes and retry manually")
                elif "rate limit" in str(e).lower() or "quota" in str(e).lower():
                    print(f"   ⚠️  This appears to be a rate limit or quota issue")
                    print(f"   💡 Recommendation: Check API quota and rate limits")
                elif attempt < max_retries - 1:
                    wait_time = 5
                    print(f"   💡 Waiting {wait_time} seconds before retry...")
                    import time
                    time.sleep(wait_time)
                
                if attempt == max_retries - 1:
                    raise GeminiAPIError(f"Gemini API request failed after {max_retries} attempts: {str(e)}")
    
    def _validate_prompt_length(self, prompt: str):
        """Validate that prompt is within token limits."""
        # Get token limits from config
        token_limits = self.config.token_limits
        safe_input_limit = token_limits["safe_input"]
        
        # More accurate token estimation
        # Characters to tokens: roughly 4 characters = 1 token
        estimated_tokens = len(prompt) / 4
        
        print(f"🔍 Validating prompt length...")
        print(f"   - Prompt length: {len(prompt):,} characters")
        print(f"   - Estimated tokens: {estimated_tokens:.0f}")
        print(f"   - Safe limit: {safe_input_limit:,}")
        
        if estimated_tokens > safe_input_limit:
            print(f"   ⚠️  WARNING: Prompt exceeds safe token limit!")
            print(f"   💡 This will likely cause a 'context too long' error")
            print(f"   💡 Consider reducing batch size or using smaller chunks")
            
            # Calculate how much we're over
            overage = estimated_tokens - safe_input_limit
            overage_percent = (overage / safe_input_limit) * 100
            print(f"   📊 Over limit by: {overage:.0f} tokens ({overage_percent:.1f}%)")
            
            # Suggest optimal batch size
            current_tables = self._estimate_tables_in_prompt(prompt)
            if current_tables > 1:
                suggested_batch_size = max(1, int(current_tables * (safe_input_limit / estimated_tokens)))
                print(f"   💡 Suggested batch size: {suggested_batch_size} tables")
        else:
            print(f"   ✅ Prompt within safe token limits")
    
    def _estimate_tables_in_prompt(self, prompt: str) -> int:
        """Estimate how many tables are in the prompt."""
        # Count table markers in the prompt
        table_markers = prompt.count("Table:")
        return table_markers if table_markers > 0 else 1
    
    async def _make_request_async(self, prompt: str) -> str:
        """Make an asynchronous request to Gemini API."""
        # For now, run sync version in thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._make_request_sync, prompt)
    
    def analyze_table(self, table: Table) -> Dict[str, Any]:
        """Analyze a table and provide business context."""
        prompt = self._build_table_prompt(table)
        response = self._make_request_sync(prompt)
        return self._parse_table_analysis(response)
    
    async def analyze_table_async(self, table: Table) -> Dict[str, Any]:
        """Analyze a table asynchronously."""
        prompt = self._build_table_prompt(table)
        response = await self._make_request_async(prompt)
        return self._parse_table_analysis(response)
    
    def analyze_column(self, column: Column, table_context: str) -> Dict[str, Any]:
        """Analyze a column and provide business meaning."""
        prompt = self._build_column_prompt(column, table_context)
        response = self._make_request_sync(prompt)
        return self._parse_column_analysis(response)
    
    async def analyze_column_async(self, column: Column, table_context: str) -> Dict[str, Any]:
        """Analyze a column asynchronously."""
        prompt = self._build_column_prompt(column, table_context)
        response = await self._make_request_async(prompt)
        return self._parse_column_analysis(response)
    
    def analyze_relationship(self, relationship: Relationship) -> Dict[str, Any]:
        """Analyze a relationship and provide business context."""
        prompt = self._build_relationship_prompt(relationship)
        response = self._make_request_sync(prompt)
        return self._parse_relationship_analysis(response)
    
    async def analyze_relationship_async(self, relationship: Relationship) -> Dict[str, Any]:
        """Analyze a relationship asynchronously."""
        prompt = self._build_relationship_prompt(relationship)
        response = await self._make_request_async(prompt)
        return self._parse_relationship_analysis(response)
    
    def analyze_table_batch(self, tables: List[Table]) -> Dict[str, Any]:
        """Analyze multiple tables in a single API call for efficiency."""
        print(f"📦 Building batch prompt for {len(tables)} tables...")
        
        # Try to build prompt, but reduce batch size if too long
        max_attempts = 3
        current_tables = tables
        
        for attempt in range(max_attempts):
            try:
                prompt = self._build_table_batch_prompt(current_tables)
                print(f"   - Batch prompt built: {len(prompt)} characters")
                
                # Validate prompt length
                self._validate_prompt_length(prompt)
                
                print(f"🤖 Sending batch analysis request...")
                response = self._make_request_sync(prompt)
                
                print(f"📋 Parsing batch response...")
                result = self._parse_table_batch_analysis(response, current_tables)
                print(f"   - Parsed {len(result)} table analyses")
                
                return result
                
            except GeminiAPIError as e:
                if "context too long" in str(e).lower() or "exceeds safe token limit" in str(e).lower():
                    if attempt < max_attempts - 1:
                        # Reduce batch size and retry
                        new_batch_size = max(5, len(current_tables) // 2)
                        print(f"   ⚠️  Prompt too long, reducing batch size from {len(current_tables)} to {new_batch_size} tables")
                        current_tables = current_tables[:new_batch_size]
                    else:
                        print(f"   ❌ Failed to create valid batch after {max_attempts} attempts")
                        raise
                else:
                    # Other error, don't retry
                    raise
        
        # Should never reach here
        raise GeminiAPIError("Failed to create valid batch")
    
    def analyze_relationship_batch(self, relationships: List[Relationship]) -> Dict[str, Any]:
        """Analyze multiple relationships in a single API call for efficiency."""
        prompt = self._build_relationship_batch_prompt(relationships)
        response = self._make_request_sync(prompt)
        return self._parse_relationship_batch_analysis(response, relationships)
    
    def analyze_whole_schema(self, tables: List[Table]) -> Dict[str, Any]:
        """Analyze the entire schema in one comprehensive API call."""
        print(f"🌟 Building whole schema prompt for {len(tables)} tables...")
        prompt = self._build_whole_schema_prompt(tables)
        print(f"   - Whole schema prompt built: {len(prompt)} characters")
        
        print(f"🤖 Sending whole schema analysis request...")
        response = self._make_request_sync(prompt)
        
        print(f"📋 Parsing whole schema response...")
        result = self._parse_whole_schema_analysis(response, tables)
        print(f"   - Parsed {len(result)} table analyses")
        
        return result
    
    def _build_table_prompt(self, table: Table) -> str:
        """Build prompt for table analysis."""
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

Please provide a JSON response with these exact field names:
{{
    "business_purpose": "What business function does this table serve?",
    "business_domain": "Which business area does this table belong to?",
    "usage_patterns": ["How is this table typically used?"],
    "data_quality_insights": ["Any potential data quality issues?"],
    "confidence_score": 0.95
}}

Focus on business meaning, not technical details. Be concise and practical.
"""
    
    def _build_column_prompt(self, column: Column, table_context: str) -> str:
        """Build prompt for column analysis."""
        default_value = f" DEFAULT {column.column_default}" if column.column_default else ""
        nullable = "NULL" if column.is_nullable else "NOT NULL"
        
        return f"""
Analyze the following database column in the context of its table:

Table Context: {table_context}
Column: {column.name}
Data Type: {column.data_type}
Nullable: {nullable}
Default: {default_value}
Position: {column.ordinal_position}

Please provide a JSON response with these exact field names:
{{
    "business_meaning": "What does this column represent in business terms?",
    "data_quality_score": 0.85,
    "business_metrics": ["What business metrics could this column support?"],
    "validation_rules": ["What validation rules should apply?"]
}}

Focus on business meaning and data quality insights. Be concise and practical.
"""
    
    def _build_relationship_prompt(self, relationship: Relationship) -> str:
        """Build prompt for relationship analysis."""
        return f"""
Analyze the following database relationship:

Source Table: {relationship.source_table} ({relationship.source_column})
Target Table: {relationship.target_table} ({relationship.target_column})
Constraint: {relationship.constraint_name}

Please provide a JSON response with these exact field names:
{{
    "business_process": "What business process does this relationship represent?",
    "data_flow": "How does data flow between these tables?",
    "impact_level": "High/Medium/Low business impact",
    "business_rules": ["What business rules govern this relationship?"]
}}

Focus on business processes and data flow. Be concise and practical.
"""
    
    def _parse_table_analysis(self, response: str) -> Dict[str, Any]:
        """Parse table analysis response from Gemini API."""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end != 0:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = ['business_purpose', 'business_domain', 'usage_patterns', 'data_quality_insights', 'confidence_score']
                for field in required_fields:
                    if field not in parsed:
                        parsed[field] = self._get_default_value(field)
                
                return parsed
            else:
                return self._get_default_table_analysis()
                
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Failed to parse table analysis response: {e}")
            return self._get_default_table_analysis()
    
    def _parse_column_analysis(self, response: str) -> Dict[str, Any]:
        """Parse column analysis response from Gemini API."""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end != 0:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = ['business_meaning', 'data_quality_score', 'business_metrics', 'validation_rules']
                for field in required_fields:
                    if field not in parsed:
                        parsed[field] = self._get_default_value(field)
                
                return parsed
            else:
                return self._get_default_column_analysis()
                
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Failed to parse column analysis response: {e}")
            return self._get_default_column_analysis()
    
    def _parse_relationship_analysis(self, response: str) -> Dict[str, Any]:
        """Parse relationship analysis response from Gemini API."""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end != 0:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = ['business_process', 'data_flow', 'impact_level', 'business_rules']
                for field in required_fields:
                    if field not in parsed:
                        parsed[field] = self._get_default_value(field)
                
                return parsed
            else:
                return self._get_default_relationship_analysis()
                
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Failed to parse relationship analysis response: {e}")
            return self._get_default_relationship_analysis()
    
    def _get_default_value(self, field: str) -> Any:
        """Get default value for a field if parsing fails."""
        defaults = {
            'business_purpose': 'Unknown business purpose',
            'business_domain': 'Unknown domain',
            'usage_patterns': ['Unknown usage patterns'],
            'data_quality_insights': ['No data quality insights available'],
            'confidence_score': 0.5,
            'business_meaning': 'Unknown business meaning',
            'data_quality_score': 0.5,
            'business_metrics': ['No business metrics identified'],
            'validation_rules': ['No validation rules identified'],
            'business_process': 'Unknown business process',
            'data_flow': 'Unknown data flow',
            'impact_level': 'Medium',
            'business_rules': ['No business rules identified']
        }
        return defaults.get(field, 'Unknown')
    
    def _get_default_table_analysis(self) -> Dict[str, Any]:
        """Get default table analysis when parsing fails."""
        return {
            'business_purpose': 'Unknown business purpose',
            'business_domain': 'Unknown domain',
            'usage_patterns': ['Unknown usage patterns'],
            'data_quality_insights': ['No data quality insights available'],
            'confidence_score': 0.5
        }
    
    def _get_default_column_analysis(self) -> Dict[str, Any]:
        """Get default column analysis when parsing fails."""
        return {
            'business_meaning': 'Unknown business meaning',
            'data_quality_score': 0.5,
            'business_metrics': ['No business metrics identified'],
            'validation_rules': ['No validation rules identified']
        }
    
    def _get_default_relationship_analysis(self) -> Dict[str, Any]:
        """Get default relationship analysis when parsing fails."""
        return {
            'business_process': 'Unknown business process',
            'data_flow': 'Unknown data flow',
            'impact_level': 'Medium',
            'business_rules': ['No business rules identified']
        }
    
    def _build_table_batch_prompt(self, tables: List[Table]) -> str:
        """Build prompt for analyzing multiple tables at once."""
        print(f"   🔨 Building batch prompt for {len(tables)} tables...")
        
        tables_info = []
        total_columns = 0
        
        for table in tables:
            columns_info = []
            for col in table.columns[:10]:  # Limit to first 10 columns to save tokens
                nullable = "NULL" if col.is_nullable else "NOT NULL"
                columns_info.append(f"  - {col.name}: {col.data_type} {nullable}")
            
            if len(table.columns) > 10:
                columns_info.append(f"  ... and {len(table.columns) - 10} more columns")
            
            total_columns += len(table.columns)
            columns_text = "\n".join(columns_info)
            primary_keys_text = ", ".join(table.primary_keys) if table.primary_keys else "None"
            
            table_info = f"""
Table: {table.name}
Columns:
{columns_text}
Primary Keys: {primary_keys_text}
"""
            tables_info.append(table_info)
        
        tables_text = "\n".join(tables_info)
        
        prompt = f"""
Analyze the following {len(tables)} database tables and provide business context for each.

{tables_text}

For each table, provide a JSON response with this structure:
{{
  "table_name_1": {{
    "business_purpose": "What this table is used for in business terms",
    "business_domain": "Business domain (e.g., Finance, HR, Sales, Inventory)",
    "usage_patterns": ["How the data is typically used"],
    "data_quality_insights": ["Observations about data quality"],
    "confidence_score": 0.8
  }},
  "table_name_2": {{
    ...
  }}
}}

Respond ONLY with valid JSON. No additional text.
"""
        
        estimated_tokens = len(prompt.split()) * 1.3
        print(f"   📊 Batch prompt stats:")
        print(f"      - Tables: {len(tables)}")
        print(f"      - Total columns: {total_columns}")
        print(f"      - Prompt length: {len(prompt)} characters")
        print(f"      - Estimated tokens: {estimated_tokens:.0f}")
        
        return prompt

    def _build_relationship_batch_prompt(self, relationships: List[Relationship]) -> str:
        """Build prompt for analyzing multiple relationships at once."""
        relationships_info = []
        
        for rel in relationships:
            rel_info = f"- {rel.source_table}.{rel.source_column} → {rel.target_table}.{rel.target_column}"
            relationships_info.append(rel_info)
        
        relationships_text = "\n".join(relationships_info)
        
        return f"""
Analyze the following {len(relationships)} database relationships and provide business context:

{relationships_text}

For each relationship, provide a JSON response with this structure:
{{
  "source_table_target_table_source_column": {{
    "business_process": "What business process this relationship supports",
    "data_flow": "Description of how data flows between tables",
    "impact_level": "High/Medium/Low - business impact if relationship breaks",
    "business_rules": ["Business rules enforced by this relationship"]
  }}
}}

Use the format "source_table_target_table_source_column" as the key.
Respond ONLY with valid JSON. No additional text.
"""

    def _parse_table_batch_analysis(self, response: str, tables: List[Table]) -> Dict[str, Any]:
        """Parse batch table analysis response."""
        try:
            # Clean and parse JSON response
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            
            batch_analysis = json.loads(cleaned_response.strip())
            
            # Ensure all tables have analysis
            result = {}
            for table in tables:
                if table.name in batch_analysis:
                    result[table.name] = batch_analysis[table.name]
                else:
                    # Provide default analysis for missing tables
                    result[table.name] = self._get_default_table_analysis()
            
            return result
            
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Failed to parse batch table analysis: {e}")
            # Return default analysis for all tables
            return {table.name: self._get_default_table_analysis() for table in tables}

    def _parse_relationship_batch_analysis(self, response: str, relationships: List[Relationship]) -> Dict[str, Any]:
        """Parse batch relationship analysis response."""
        try:
            # Clean and parse JSON response
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            
            batch_analysis = json.loads(cleaned_response.strip())
            
            # Map relationships to analysis
            result = {}
            for rel in relationships:
                rel_key = f"{rel.source_table}_{rel.target_table}_{rel.source_column}"
                if rel_key in batch_analysis:
                    result[rel_key] = batch_analysis[rel_key]
                else:
                    # Provide default analysis for missing relationships
                    result[rel_key] = self._get_default_relationship_analysis()
            
            return result
            
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Failed to parse batch relationship analysis: {e}")
            # Return default analysis for all relationships
            return {f"{rel.source_table}_{rel.target_table}_{rel.source_column}": 
                   self._get_default_relationship_analysis() for rel in relationships}

    def _build_whole_schema_prompt(self, tables: List[Table]) -> str:
        """Build prompt for analyzing the entire schema in one call."""
        print(f"   🌟 Building whole schema prompt for {len(tables)} tables...")
        
        # Create a condensed but comprehensive schema overview
        schema_overview = []
        total_columns = 0
        
        for table in tables:
            # Limit columns to save tokens but keep essential info
            columns_info = []
            for col in table.columns[:8]:  # Top 8 columns only
                nullable = "NULL" if col.is_nullable else "NOT NULL"
                columns_info.append(f"    {col.name}: {col.data_type} {nullable}")
            
            if len(table.columns) > 8:
                columns_info.append(f"    ... and {len(table.columns) - 8} more columns")
            
            total_columns += len(table.columns)
            columns_text = "\n".join(columns_info)
            primary_keys_text = ", ".join(table.primary_keys) if table.primary_keys else "None"
            
            table_overview = f"""
  {table.name}:
{columns_text}
    Primary Keys: {primary_keys_text}
"""
            schema_overview.append(table_overview)
        
        schema_text = "\n".join(schema_overview)
        
        prompt = f"""
You are analyzing a complete database schema with {len(tables)} tables. This appears to be an ERP/business system.

COMPLETE SCHEMA OVERVIEW:
{schema_text}

Analyze this entire schema comprehensively and provide business context for each table. Consider:
1. How tables relate to each other in business processes
2. The overall business domain and system purpose  
3. Data flow patterns across the schema
4. Business domains represented (Accounting, Sales, HR, Inventory, etc.)

Provide a JSON response with this structure:
{{
  "table_name_1": {{
    "business_purpose": "Detailed business purpose considering the full schema context",
    "business_domain": "Primary business domain (Accounting/Sales/HR/Inventory/CRM/System/Other)",
    "usage_patterns": ["How this table is used in business processes"],
    "data_quality_insights": ["Data quality observations"],
    "confidence_score": 0.9,
    "related_tables": ["Key tables this connects to in business processes"]
  }},
  "table_name_2": {{
    ...
  }}
}}

CRITICAL: Analyze ALL {len(tables)} tables. Use the full schema context to provide richer, more accurate business insights.
Respond ONLY with valid JSON. No additional text.
"""
        
        estimated_tokens = len(prompt.split()) * 1.3
        print(f"   📊 Whole schema prompt stats:")
        print(f"      - Tables: {len(tables)}")
        print(f"      - Total columns: {total_columns}")
        print(f"      - Prompt length: {len(prompt)} characters")
        print(f"      - Estimated tokens: {estimated_tokens:.0f}")
        print(f"      - Token limit: 30,720 (Gemini Pro)")
        
        if estimated_tokens > 30000:
            print(f"      ⚠️  WARNING: Estimated tokens exceed Gemini Pro limit!")
            print(f"      💡 This will likely fail with a token limit error")
        
        return prompt

    def _parse_whole_schema_analysis(self, response: str, tables: List[Table]) -> Dict[str, Any]:
        """Parse whole schema analysis response."""
        try:
            # Clean and parse JSON response
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            
            schema_analysis = json.loads(cleaned_response.strip())
            
            # Ensure all tables have analysis
            result = {}
            analyzed_count = 0
            
            for table in tables:
                if table.name in schema_analysis:
                    result[table.name] = schema_analysis[table.name]
                    analyzed_count += 1
                else:
                    # Provide default analysis for missing tables
                    result[table.name] = self._get_default_table_analysis()
            
            print(f"✅ Successfully analyzed {analyzed_count}/{len(tables)} tables from whole schema response")
            return result
            
        except (json.JSONDecodeError, KeyError) as e:
            print(f"❌ Failed to parse whole schema analysis: {e}")
            print(f"Response preview: {response[:500]}...")
            # Return default analysis for all tables
            return {table.name: self._get_default_table_analysis() for table in tables}

    def get_api_usage_stats(self) -> Dict[str, Any]:
        """Get current API usage statistics."""
        return {
            'requests_made': len(self.rate_limiter.requests),
            'rate_limit': self.config.rate_limit,
            'time_window': self.config.rate_window,
            'can_make_request': self.rate_limiter.can_make_request()
        }


class GeminiAPIError(Exception):
    """Custom exception for Gemini API errors."""
    pass


def test_gemini_api():
    """Test function to verify Gemini API connectivity and functionality."""
    import os
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Check if API key exists
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        return False
    
    print("🧪 Testing Gemini API connectivity...")
    
    try:
        # Test basic configuration
        genai.configure(api_key=api_key)
        print("✅ API key configured successfully")
        
        # Test model initialization
        model = genai.GenerativeModel("gemini-pro")
        print("✅ Model initialized successfully")
        
        # Test simple prompt
        test_prompt = "Hello! Please respond with 'API test successful' and nothing else."
        print("🔌 Testing simple API call...")
        
        response = model.generate_content(test_prompt)
        
        if response.text:
            print(f"✅ API call successful!")
            print(f"   Response: {response.text}")
            return True
        else:
            print("❌ Empty response received")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {type(e).__name__}: {e}")
        return False


def test_batch_prompt_building():
    """Test function to verify prompt building and token estimation."""
    from ..models.schema import Table, Column
    
    print("\n🧪 Testing batch prompt building...")
    
    # Create test tables
    test_tables = []
    for i in range(5):
        columns = [
            Column(name=f"col_{j}", data_type="varchar", is_nullable=True, 
                   column_default=None, ordinal_position=j, character_maximum_length=255,
                   numeric_precision=None, numeric_scale=None)
            for j in range(3)
        ]
        
        table = Table(
            name=f"test_table_{i}",
            schema="test",
            columns=columns,
            primary_keys=[f"col_1"],
            indexes=[]
        )
        test_tables.append(table)
    
    # Test prompt building
    try:
        from .gemini import GeminiClient
        from ..config import GeminiConfig
        
        # Create test config
        config = GeminiConfig(api_key="test_key")
        client = GeminiClient(config)
        
        # Test batch prompt
        prompt = client._build_table_batch_prompt(test_tables)
        
        print(f"✅ Batch prompt built successfully")
        print(f"   - Tables: {len(test_tables)}")
        print(f"   - Prompt length: {len(prompt):,} characters")
        print(f"   - Estimated tokens: {len(prompt) / 4:.0f}")
        
        # Test token validation
        client._validate_prompt_length(prompt)
        
        return True
        
    except Exception as e:
        print(f"❌ Prompt building test failed: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    """Run tests if script is executed directly."""
    print("🚀 Running Gemini API tests...")
    
    # Test 1: API connectivity
    api_success = test_gemini_api()
    
    # Test 2: Prompt building
    prompt_success = test_batch_prompt_building()
    
    # Summary
    print("\n📊 Test Results:")
    print(f"   API Connectivity: {'✅ PASS' if api_success else '❌ FAIL'}")
    print(f"   Prompt Building: {'✅ PASS' if prompt_success else '❌ PASS'}")
    
    if api_success and prompt_success:
        print("\n🎉 All tests passed! Gemini API is ready to use.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.") 
