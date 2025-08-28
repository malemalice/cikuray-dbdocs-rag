# Technical Requirements Document (TRD)
## Database Schema to RAG Tool

**Version:** 1.0  
**Date:** December 2024  
**Technical Lead:** Development Team  
**Reviewers:** Senior Developers, DevOps Engineers, Security Team

---

## 🎯 Technical Overview

### System Purpose
A Python-based command-line tool that automatically scans database schemas, analyzes them using AI (Gemini API), and generates RAG-ready JSON documents for integration with vector databases and AI systems.

### Technical Architecture
- **Language:** Python 3.9+
- **Architecture:** Modular, command-line application
- **Pattern:** Service-oriented with clear separation of concerns
- **Deployment:** Standalone executable with configuration files

---

## 🔧 System Requirements

### Runtime Environment
- **Python Version:** 3.9 or higher
- **Operating Systems:** macOS 10.15+, Ubuntu 18.04+, Windows 10+
- **Memory:** Minimum 2GB RAM, Recommended 4GB RAM
- **Storage:** Minimum 100MB free space
- **Network:** Internet access for Gemini API calls

### Database Requirements
- **PostgreSQL:** Version 12.0 or higher
- **MySQL:** Version 8.0 or higher
- **Connection:** TCP/IP access with valid credentials
- **Permissions:** SELECT access to information_schema

### External Dependencies
- **Gemini API:** Google AI Studio account with API key
- **Network:** HTTPS access to Google AI services
- **Rate Limits:** 15 requests per minute (Gemini API standard)

---

## 🏗️ System Architecture

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CLI Interface │───▶│  Core Services  │───▶│  Output Files   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │  Database Layer │
                       └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   AI Analysis   │
                       └─────────────────┘
```

### Component Architecture
```
app/
├── __init__.py
├── config.py              # Configuration management
├── database/              # Database connectivity
│   ├── __init__.py
│   ├── base.py           # Abstract base class
│   ├── postgresql.py     # PostgreSQL implementation
│   └── mysql.py          # MySQL implementation
├── ai/                    # AI integration
│   ├── __init__.py
│   ├── gemini.py         # Gemini API client
│   └── prompts.py        # Prompt templates
├── models/                # Data models
│   ├── __init__.py
│   ├── schema.py         # Schema data models
│   └── output.py         # Output data models
├── services/              # Business logic
│   ├── __init__.py
│   ├── scanner.py        # Schema scanning orchestration
│   ├── analyzer.py       # AI analysis orchestration
│   └── generator.py      # Document generation
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── helpers.py        # Common utilities
│   └── validators.py     # Data validation
└── cli/                   # Command line interface
    ├── __init__.py
    └── commands.py       # CLI command definitions
```

---

## 📊 Data Models & Structures

### Core Data Models

#### Database Schema Model
```python
@dataclass
class Column:
    name: str
    data_type: str
    is_nullable: bool
    column_default: Optional[str]
    ordinal_position: int
    character_maximum_length: Optional[int]
    numeric_precision: Optional[int]
    numeric_scale: Optional[int]

@dataclass
class Table:
    name: str
    schema: str
    columns: List[Column]
    primary_keys: List[str]
    indexes: List[str]
    business_context: Optional[str] = None

@dataclass
class Relationship:
    source_table: str
    source_column: str
    target_table: str
    target_column: str
    constraint_name: str
    business_meaning: Optional[str] = None

@dataclass
class DatabaseSchema:
    database_name: str
    database_type: str
    schema_name: str
    tables: List[Table]
    relationships: List[Relationship]
    scan_timestamp: datetime
    version: str
```

#### AI Analysis Models
```python
@dataclass
class TableAnalysis:
    table_name: str
    business_purpose: str
    business_domain: str
    usage_patterns: List[str]
    data_quality_insights: List[str]
    confidence_score: float

@dataclass
class ColumnAnalysis:
    column_name: str
    business_meaning: str
    data_quality_score: float
    business_metrics: List[str]
    validation_rules: List[str]

@dataclass
class RelationshipAnalysis:
    source_table: str
    target_table: str
    business_process: str
    data_flow_description: str
    impact_level: str
```

#### Output Models
```python
@dataclass
class SchemaOutput:
    metadata: Dict[str, Any]
    tables: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    business_summary: Dict[str, Any]
    data_dictionary: Dict[str, Any]
    erd_description: str
    business_metrics: List[Dict[str, Any]]
```

---

## 🔌 Database Integration

### PostgreSQL Implementation

#### Connection Management
```python
class PostgreSQLScanner(BaseScanner):
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection_string = self._build_connection_string()
    
    def _build_connection_string(self) -> str:
        return f"postgresql://{self.config.username}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.database}"
    
    def connect(self) -> psycopg2.extensions.connection:
        return psycopg2.connect(self.connection_string)
```

#### Schema Extraction Queries
```sql
-- Table and column information
SELECT 
    c.table_name,
    c.column_name,
    c.data_type,
    c.is_nullable,
    c.column_default,
    c.ordinal_position,
    c.character_maximum_length,
    c.numeric_precision,
    c.numeric_scale
FROM information_schema.columns c
WHERE c.table_schema = %s
ORDER BY c.table_name, c.ordinal_position;

-- Foreign key relationships
SELECT
    tc.table_name AS source_table,
    kcu.column_name AS source_column,
    ccu.table_name AS target_table,
    ccu.column_name AS target_column,
    tc.constraint_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
    ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage ccu
    ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND tc.table_schema = %s;

-- Primary keys
SELECT
    tc.table_name,
    kcu.column_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
    ON tc.constraint_name = kcu.constraint_name
WHERE tc.constraint_type = 'PRIMARY KEY'
  AND tc.table_schema = %s;

-- Indexes
SELECT
    schemaname,
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = %s;
```

### MySQL Implementation

#### Connection Management
```python
class MySQLScanner(BaseScanner):
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection_params = {
            'host': config.host,
            'port': config.port,
            'user': config.username,
            'password': config.password,
            'database': config.database,
            'charset': 'utf8mb4',
            'autocommit': True
        }
    
    def connect(self) -> mysql.connector.MySQLConnection:
        return mysql.connector.connect(**self.connection_params)
```

#### Schema Extraction Queries
```sql
-- Table and column information
SELECT 
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT,
    ORDINAL_POSITION,
    CHARACTER_MAXIMUM_LENGTH,
    NUMERIC_PRECISION,
    NUMERIC_SCALE
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = %s
ORDER BY TABLE_NAME, ORDINAL_POSITION;

-- Foreign key relationships
SELECT
    TABLE_NAME AS source_table,
    COLUMN_NAME AS source_column,
    REFERENCED_TABLE_NAME AS target_table,
    REFERENCED_COLUMN_NAME AS target_column,
    CONSTRAINT_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE REFERENCED_TABLE_SCHEMA = %s
  AND REFERENCED_TABLE_NAME IS NOT NULL;

-- Primary keys
SELECT
    TABLE_NAME,
    COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = %s
  AND CONSTRAINT_NAME = 'PRIMARY';

-- Indexes
SELECT
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    NON_UNIQUE
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = %s
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;
```

---

## 🤖 AI Integration

### Gemini API Client

#### Client Implementation
```python
class GeminiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = genai.GenerativeModel('gemini-pro')
        self.rate_limiter = RateLimiter(max_requests=15, time_window=60)
    
    async def analyze_table(self, table: Table) -> TableAnalysis:
        prompt = self._build_table_prompt(table)
        response = await self._make_request(prompt)
        return self._parse_table_analysis(response)
    
    async def analyze_column(self, column: Column, table_context: str) -> ColumnAnalysis:
        prompt = self._build_column_prompt(column, table_context)
        response = await self._make_request(prompt)
        return self._parse_column_analysis(response)
    
    async def analyze_relationship(self, relationship: Relationship) -> RelationshipAnalysis:
        prompt = self._build_relationship_prompt(relationship)
        response = await self._make_request(prompt)
        return self._parse_relationship_analysis(response)
```

#### Prompt Templates

##### Table Analysis Prompt
```python
TABLE_ANALYSIS_PROMPT = """
Analyze the following database table and provide business context:

Table Name: {table_name}
Columns: {columns}
Primary Keys: {primary_keys}
Indexes: {indexes}

Please provide:
1. Business Purpose: What business function does this table serve?
2. Business Domain: Which business area does this table belong to?
3. Usage Patterns: How is this table typically used?
4. Data Quality Insights: Any potential data quality issues?
5. Confidence Score: How confident are you in this analysis (0-1)?

Format your response as JSON with these exact field names.
"""
```

##### Column Analysis Prompt
```python
COLUMN_ANALYSIS_PROMPT = """
Analyze the following database column in the context of its table:

Table: {table_name} - {table_purpose}
Column: {column_name}
Data Type: {data_type}
Nullable: {is_nullable}
Default: {default_value}

Please provide:
1. Business Meaning: What does this column represent in business terms?
2. Data Quality Score: Rate data quality from 0-1
3. Business Metrics: What business metrics could this column support?
4. Validation Rules: What validation rules should apply?

Format your response as JSON with these exact field names.
"""
```

##### Relationship Analysis Prompt
```python
RELATIONSHIP_ANALYSIS_PROMPT = """
Analyze the following database relationship:

Source Table: {source_table} ({source_column})
Target Table: {target_table} ({target_column})

Please provide:
1. Business Process: What business process does this relationship represent?
2. Data Flow: How does data flow between these tables?
3. Impact Level: High/Medium/Low business impact
4. Business Rules: What business rules govern this relationship?

Format your response as JSON with these exact field names.
"""
```

---

## 📤 Output Generation

### Document Structure

#### Complete Schema JSON
```json
{
  "metadata": {
    "version": "1.0.0",
    "scan_timestamp": "2024-12-01T10:00:00Z",
    "database_name": "example_db",
    "database_type": "postgresql",
    "schema_name": "public",
    "total_tables": 25,
    "total_relationships": 18,
    "scan_duration_seconds": 45
  },
  "tables": [
    {
      "name": "users",
      "schema": "public",
      "columns": [...],
      "primary_keys": ["id"],
      "indexes": [...],
      "business_context": {
        "purpose": "Stores user account information",
        "domain": "User Management",
        "usage_patterns": ["Authentication", "User Profiles"],
        "data_quality_insights": ["Email validation required"],
        "confidence_score": 0.95
      }
    }
  ],
  "relationships": [...],
  "business_summary": {...},
  "data_dictionary": {...},
  "erd_description": "...",
  "business_metrics": [...]
}
```

#### Business Summary JSON
```json
{
  "business_overview": {
    "total_business_domains": 8,
    "primary_domains": ["User Management", "E-commerce", "Analytics"],
    "data_quality_score": 0.87,
    "complexity_level": "Medium"
  },
  "key_business_entities": [
    {
      "entity": "User",
      "tables": ["users", "user_profiles", "user_preferences"],
      "business_importance": "High"
    }
  ],
  "business_processes": [
    {
      "process": "User Registration",
      "tables_involved": ["users", "user_profiles"],
      "data_flow": "users → user_profiles"
    }
  ],
  "recommended_kpis": [
    {
      "kpi": "User Growth Rate",
      "tables": ["users"],
      "calculation": "Monthly new user count"
    }
  ]
}
```

### File Organization
```
output/
├── schema_analysis_20241201_100000/
│   ├── complete_schema.json          # Full schema with AI analysis
│   ├── business_summary.json         # Business-focused summary
│   ├── data_dictionary.json          # Detailed data dictionary
│   ├── relationships.json            # Table relationships
│   ├── business_metrics.json         # Identified KPIs and metrics
│   ├── erd_description.md            # Human-readable ERD
│   └── metadata.json                 # Scan metadata and configuration
```

---

## ⚙️ Configuration Management

### Environment Variables
```bash
# Database Configuration
DB_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=example_db
DB_USER=username
DB_PASSWORD=password
DB_SCHEMA=public

# AI Configuration
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-pro
GEMINI_MAX_RETRIES=3
GEMINI_TIMEOUT=30

# Output Configuration
OUTPUT_DIR=./output
LOG_LEVEL=INFO
BATCH_SIZE=10
```

### Configuration File (config.yaml)
```yaml
database:
  postgresql:
    default_port: 5432
    default_schema: public
    connection_timeout: 30
    query_timeout: 60
  
  mysql:
    default_port: 3306
    connection_timeout: 30
    query_timeout: 60

ai:
  gemini:
    model: gemini-pro
    max_retries: 3
    timeout: 30
    rate_limit: 15
    rate_window: 60

output:
  default_directory: ./output
  file_formats: [json, md]
  include_metadata: true
  timestamp_format: "%Y%m%d_%H%M%S"

logging:
  level: INFO
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: logs/schema_scanner.log
  max_size: 10MB
  backup_count: 5
```

---

## 🔒 Security Requirements

### Credential Management
- **No hardcoded credentials** in source code
- **Environment variable** configuration only
- **Secure credential storage** for production deployments
- **Credential rotation** support

### Database Security
- **SSL/TLS encryption** for database connections
- **Connection pooling** with secure defaults
- **Query parameterization** to prevent SQL injection
- **Minimal privilege** database accounts

### API Security
- **API key encryption** in configuration
- **Rate limiting** to prevent abuse
- **Request validation** and sanitization
- **Secure error handling** (no sensitive data in logs)

### Output Security
- **No PII exposure** in generated documents
- **Data anonymization** for sensitive fields
- **Access control** for output directories
- **Audit logging** for all operations

---

## 📈 Performance Requirements

### Response Time
- **Schema Scan:** <5 minutes for 100 tables
- **AI Analysis:** <2 minutes for 100 tables
- **Document Generation:** <1 minute for complete output
- **Total Processing:** <8 minutes end-to-end

### Throughput
- **Concurrent Scans:** Support up to 5 simultaneous operations
- **Large Schemas:** Handle 1000+ tables efficiently
- **Batch Processing:** Process tables in configurable batches
- **Memory Usage:** <2GB RAM for large schemas

### Scalability
- **Horizontal Scaling:** Stateless design for multiple instances
- **Vertical Scaling:** Efficient resource utilization
- **Caching:** Intelligent caching of AI analysis results
- **Async Processing:** Non-blocking operations where possible

---

## 🧪 Testing Requirements

### Unit Testing
- **Coverage Target:** 90%+ code coverage
- **Framework:** pytest with mocking
- **Database Tests:** SQLite in-memory for testing
- **AI Tests:** Mock Gemini API responses

### Integration Testing
- **Test Databases:** PostgreSQL and MySQL test instances
- **Real API Calls:** Test with Gemini API (limited)
- **End-to-End:** Complete workflow testing
- **Performance Testing:** Load and stress testing

### Test Data
- **Sample Schemas:** Realistic database schemas
- **Edge Cases:** Complex relationships and constraints
- **Error Scenarios:** Connection failures, API errors
- **Performance Data:** Large schemas for benchmarking

---

## 🚀 Deployment & Operations

### Build & Packaging
```python
# setup.py
from setuptools import setup, find_packages

setup(
    name="db-schema-to-rag",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "psycopg2-binary>=2.9.0",
        "mysql-connector-python>=8.0.0",
        "google-generativeai>=0.3.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "rich>=13.0.0",
        "click>=8.0.0",
        "pyyaml>=6.0.0"
    ],
    entry_points={
        "console_scripts": [
            "db-schema-to-rag=app.cli.main:main"
        ]
    }
)
```

### Docker Support
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT ["python", "main.py"]
```

### Monitoring & Logging
- **Structured Logging:** JSON format for production
- **Performance Metrics:** Processing time, success rates
- **Error Tracking:** Detailed error logging and reporting
- **Health Checks:** Application health monitoring

---

## 🔄 Error Handling & Recovery

### Error Categories
1. **Connection Errors:** Database connectivity issues
2. **Query Errors:** SQL execution failures
3. **API Errors:** Gemini API failures
4. **Validation Errors:** Data validation failures
5. **System Errors:** Memory, disk, network issues

### Recovery Strategies
- **Automatic Retry:** Exponential backoff for transient errors
- **Graceful Degradation:** Continue processing with partial results
- **Error Reporting:** Detailed error messages with context
- **Rollback Support:** Revert partial changes on failure

### Error Logging
```python
import logging
import traceback

def handle_error(error: Exception, context: str):
    logger.error(f"Error in {context}: {str(error)}")
    logger.debug(f"Traceback: {traceback.format_exc()}")
    
    if isinstance(error, DatabaseConnectionError):
        return handle_connection_error(error)
    elif isinstance(error, GeminiAPIError):
        return handle_api_error(error)
    else:
        return handle_unknown_error(error)
```

---

## 📚 Documentation Requirements

### Code Documentation
- **Docstrings:** All public methods and classes
- **Type Hints:** Complete type annotations
- **Inline Comments:** Complex logic explanations
- **API Documentation:** OpenAPI/Swagger for future REST API

### User Documentation
- **Installation Guide:** Step-by-step setup instructions
- **Configuration Guide:** Environment variables and config files
- **Usage Examples:** Common use cases and workflows
- **Troubleshooting:** Common issues and solutions

### Technical Documentation
- **Architecture Diagrams:** System design and flow
- **API Reference:** Internal API documentation
- **Database Schema:** Internal data models
- **Deployment Guide:** Production deployment instructions

---

## 🔮 Future Technical Considerations

### Scalability Improvements
- **Microservices Architecture:** Split into separate services
- **Message Queues:** Async processing with RabbitMQ/Kafka
- **Distributed Processing:** Handle multiple databases simultaneously
- **Cloud-Native:** Kubernetes deployment and scaling

### Performance Optimizations
- **Parallel Processing:** Concurrent database and AI operations
- **Caching Layer:** Redis for frequently accessed data
- **Database Optimization:** Connection pooling and query optimization
- **AI Model Optimization:** Batch processing and result caching

### Integration Capabilities
- **REST API:** HTTP interface for automation
- **Webhooks:** Event-driven processing
- **Plugin System:** Extensible architecture for custom analyzers
- **API Gateway:** Rate limiting and authentication

### Monitoring & Observability
- **Metrics Collection:** Prometheus integration
- **Distributed Tracing:** OpenTelemetry support
- **Alerting:** Automated error notifications
- **Dashboard:** Grafana dashboards for monitoring
