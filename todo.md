# Database Schema to RAG Tool - Todo List

## 🎯 Project Overview
A Python tool that scans database schemas (MySQL/PostgreSQL), analyzes them using AI (Gemini API), and converts them to RAG-ready JSON documents.

## 🚀 Core Features

### 1. Database Schema Scanning
- [ ] **PostgreSQL Schema Scanner**
  - [ ] Extract table information using `information_schema.columns`
  - [ ] Extract foreign key relationships using `information_schema.table_constraints`
  - [ ] Extract primary keys and indexes
  - [ ] Handle different PostgreSQL schemas (public, custom schemas)

- [ ] **MySQL Schema Scanner**
  - [ ] Extract table information using `information_schema.columns`
  - [ ] Extract foreign key relationships using `information_schema.key_column_usage`
  - [ ] Extract primary keys and indexes
  - [ ] Handle different MySQL databases

### 2. AI Analysis & Document Generation
- [ ] **Gemini API Integration**
  - [ ] API key configuration
  - [ ] Rate limiting and error handling
  - [ ] Prompt engineering for schema analysis

- [ ] **Schema Analysis Prompts**
  - [ ] Table meaning and purpose analysis
  - [ ] Business domain identification
  - [ ] Data dictionary generation
  - [ ] ERD (Entity Relationship Diagram) generation
  - [ ] Business metrics identification
  - [ ] Column business meaning analysis

### 3. Output Generation
- [ ] **JSON Document Structure**
  - [ ] Table metadata (name, columns, types, constraints)
  - [ ] Relationship mappings (foreign keys, dependencies)
  - [ ] AI-generated business context
  - [ ] Data dictionary with business definitions
  - [ ] ERD representation
  - [ ] Business metrics and KPIs

## 📋 Implementation Steps

### Phase 1: Project Setup & Core Infrastructure
1. [ ] **Project Structure Setup**
   ```
   DbSchemaToRAG/
   ├── app/
   │   ├── __init__.py
   │   ├── config.py          # Environment config
   │   ├── database/
   │   │   ├── __init__.py
   │   │   ├── postgresql.py  # PostgreSQL scanner
   │   │   └── mysql.py       # MySQL scanner
   │   ├── ai/
   │   │   ├── __init__.py
   │   │   └── gemini.py      # Gemini API integration
   │   ├── models/
   │   │   ├── __init__.py
   │   │   └── schema.py      # Pydantic models
   │   ├── services/
   │   │   ├── __init__.py
   │   │   ├── scanner.py     # Schema scanning orchestration
   │   │   └── analyzer.py    # AI analysis orchestration
   │   └── utils/
   │       ├── __init__.py
   │       └── helpers.py     # Utility functions
   ├── output/                 # Generated documents
   ├── .env.example           # Environment variables template
   ├── requirements.txt       # Python dependencies
   ├── main.py               # CLI entry point
   └── README.md
   ```

2. [ ] **Environment Configuration**
   - [ ] Create `.env.example` with all required variables
   - [ ] Database connection parameters (host, port, user, password, database)
   - [ ] Gemini API key
   - [ ] Output directory configuration

3. [ ] **Dependencies Setup**
   - [ ] `psycopg2-binary` for PostgreSQL
   - [ ] `mysql-connector-python` for MySQL
   - [ ] `google-generativeai` for Gemini API
   - [ ] `pydantic` for data validation
   - [ ] `python-dotenv` for environment management
   - [ ] `rich` for CLI output formatting

### Phase 2: Database Scanning Implementation
4. [ ] **PostgreSQL Scanner**
   - [ ] Implement connection handling
   - [ ] Execute schema query:
     ```sql
     SELECT 
         table_name,
         column_name,
         data_type,
         is_nullable,
         column_default
     FROM information_schema.columns
     WHERE table_schema = 'public'
     ORDER BY table_name, ordinal_position;
     ```
   - [ ] Execute relationship query:
     ```sql
     SELECT
         tc.table_name AS source_table,
         kcu.column_name AS source_column,
         ccu.table_name AS target_table,
         ccu.column_name AS target_column
     FROM 
         information_schema.table_constraints AS tc
     JOIN information_schema.key_column_usage AS kcu
         ON tc.constraint_name = kcu.constraint_name
     JOIN information_schema.constraint_column_usage AS ccu
         ON ccu.constraint_name = tc.constraint_name
     WHERE tc.constraint_type = 'FOREIGN KEY'
       AND tc.table_schema = 'public';
     ```
   - [ ] Extract primary keys and indexes
   - [ ] Handle schema parameterization

5. [ ] **MySQL Scanner**
   - [ ] Implement connection handling
   - [ ] Execute schema query (similar to PostgreSQL)
   - [ ] Execute relationship query (MySQL-specific syntax)
   - [ ] Extract primary keys and indexes
   - [ ] Handle database parameterization

6. [ ] **Data Models**
   - [ ] Create Pydantic models for table metadata
   - [ ] Create Pydantic models for relationships
   - [ ] Create Pydantic models for complete schema

### Phase 3: AI Analysis Implementation
7. [ ] **Gemini API Integration**
   - [ ] Set up API client with authentication
   - [ ] Implement rate limiting and retry logic
   - [ ] Create prompt templates for different analysis types

8. **AI Analysis Prompts**
   - [ ] **Table Analysis Prompt**: Analyze table purpose, business domain, and usage
   - [ ] **Column Analysis Prompt**: Understand column business meaning and data quality
   - [ ] **Relationship Analysis Prompt**: Identify business processes and data flows
   - [ ] **Business Metrics Prompt**: Extract potential KPIs and business metrics
   - [ ] **ERD Generation Prompt**: Create entity relationship descriptions

9. **Analysis Orchestration**
   - [ ] Coordinate schema scanning and AI analysis
   - [ ] Handle large schemas with batching
   - [ ] Implement progress tracking and error handling

### Phase 4: Document Generation & Output
10. **JSON Document Structure**
    - [ ] Schema metadata section
    - [ ] Table definitions with business context
    - [ ] Relationship mappings with business meaning
    - [ ] Data dictionary with business definitions
    - [ ] ERD representation
    - [ ] Business metrics and KPIs
    - [ ] Data quality insights

11. **Output Generation**
    - [ ] Generate timestamped output files
    - [ ] Create both detailed and summary versions
    - [ ] Include metadata about the scanning process
    - [ ] Generate human-readable summaries

### Phase 5: CLI Interface & User Experience
12. **Command Line Interface**
    - [ ] Database type selection (PostgreSQL/MySQL)
    - [ ] Connection parameter input
    - [ ] Output directory specification
    - [ ] Progress indicators and logging
    - [ ] Error handling and user feedback

13. **Configuration Management**
    - [ ] Load environment variables
    - [ ] Validate configuration
    - [ ] Provide helpful error messages for missing config

## 🔧 Technical Requirements

### Database Support
- PostgreSQL 12+
- MySQL 8.0+
- Connection pooling for large schemas
- Timeout handling for slow connections

### AI Integration
- Gemini API rate limiting
- Prompt optimization for consistent results
- Error handling for API failures
- Result caching for cost optimization

### Performance Considerations
- Batch processing for large schemas
- Progress tracking for long-running operations
- Memory management for large datasets
- Async processing where beneficial

## 📁 Output File Structure
```
output/
├── schema_analysis_YYYYMMDD_HHMMSS/
│   ├── complete_schema.json          # Full schema with AI analysis
│   ├── business_summary.json         # Business-focused summary
│   ├── data_dictionary.json          # Detailed data dictionary
│   ├── relationships.json            # Table relationships
│   ├── business_metrics.json         # Identified KPIs and metrics
│   └── metadata.json                 # Scan metadata and configuration
```

## 🚀 Usage Examples
```bash
# Basic usage
python main.py --db-type postgresql --host localhost --database mydb

# With custom output directory
python main.py --db-type mysql --host localhost --database mydb --output ./my_docs

# With custom schema
python main.py --db-type postgresql --schema custom_schema --database mydb
```

## 🧪 Testing Strategy
- [ ] Unit tests for database scanners
- [ ] Unit tests for AI analysis
- [ ] Integration tests with test databases
- [ ] Mock tests for Gemini API
- [ ] End-to-end testing with sample schemas

## 📚 Future Enhancements
- [ ] REST API interface
- [ ] Web UI for configuration and monitoring
- [ ] Support for more database types (SQLite, Oracle)
- [ ] Advanced AI analysis (data lineage, impact analysis)
- [ ] Integration with popular RAG frameworks
- [ ] Scheduled scanning and monitoring
- [ ] Export to different formats (Markdown, HTML, PDF)
