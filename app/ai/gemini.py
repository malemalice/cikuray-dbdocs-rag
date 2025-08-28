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
        self.model = genai.GenerativeModel(config.model)
        self.rate_limiter = RateLimiter(
            max_requests=config.rate_limit,
            time_window=config.rate_window
        )
        self.session = None
    
    def _make_request_sync(self, prompt: str) -> str:
        """Make a synchronous request to Gemini API."""
        try:
            # Wait for rate limit if needed
            self.rate_limiter.wait_if_needed()
            
            # Make the API call
            response = self.model.generate_content(prompt)
            
            if response.text:
                return response.text
            else:
                raise ValueError("Empty response from Gemini API")
                
        except Exception as e:
            raise GeminiAPIError(f"Gemini API request failed: {str(e)}")
    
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
