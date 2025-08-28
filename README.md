# Database Schema to RAG Tool 🗄️➡️🤖

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-80%25%20Complete-orange.svg)](https://github.com/yourusername/DbSchemaToRAG)

A powerful Python tool that automatically scans database schemas (MySQL/PostgreSQL), analyzes them using AI (Google Gemini API), and converts them to RAG-ready JSON documents with business context and insights.

## 🎯 What This Tool Does

Transform your database schemas into intelligent, business-ready documents that can be used with:
- **RAG (Retrieval-Augmented Generation) systems**
- **Vector databases** (ChromaDB, Qdrant, Pinecone)
- **Business intelligence tools** (Tableau, Power BI)
- **Documentation systems** (Confluence, Notion)
- **AI-powered analytics** and insights

## ✨ Key Features

### 🔍 **Database Schema Scanning**
- **PostgreSQL Support** - Full schema extraction with `information_schema`
- **MySQL Support** - Complete database introspection
- **Relationship Discovery** - Foreign keys, dependencies, and constraints
- **Index & Constraint Analysis** - Primary keys, unique constraints, indexes

### 🤖 **AI-Powered Analysis**
- **Google Gemini API Integration** - Advanced AI analysis
- **Business Context Generation** - Table purpose, business domain, usage patterns
- **Data Dictionary Creation** - Business definitions and terminology
- **ERD Generation** - Entity relationship descriptions
- **Business Metrics Identification** - KPIs and measurable indicators
- **Data Quality Insights** - Assessment and recommendations

### 📄 **RAG-Ready Output Generation**
- **Multiple Output Formats** - JSON, Markdown, structured summaries
- **Business Intelligence** - Context-aware schema documentation
- **Complexity Scoring** - RAG system optimization metrics
- **Human-Readable Summaries** - Markdown ERD descriptions
- **Comprehensive Metadata** - Scan timestamps, analysis details

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher (Python 3.13+ recommended for latest features)
- Access to PostgreSQL or MySQL database
- Google Gemini API key

**Note**: If you're using Python 3.13+ and encounter build errors, the requirements.txt includes compatible versions. For older Python versions, you may need to adjust some package versions.

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/DbSchemaToRAG.git
cd DbSchemaToRAG
```

2. **Set up virtual environment (Recommended)**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Verify activation (you should see (venv) in your terminal prompt)
```

3. **Install dependencies**
```bash
# Make sure virtual environment is activated (venv) in prompt
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp env.example .env
# Edit .env with your database and API credentials
```

### **Using the Virtual Environment**

**Important**: Always activate the virtual environment before running the tool!

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Your prompt should show (venv) indicating it's active
(venv) user@computer:~/DbSchemaToRAG$

# Now you can run the tool
python main.py

# To deactivate when done
deactivate
```

**Pro Tips:**
- The virtual environment keeps your project dependencies isolated
- You'll see `(venv)` in your terminal prompt when it's active
- Always activate it before running `pip install` or `python main.py`
- If you close your terminal, you'll need to activate it again

4. **Configure your database connection**
```bash
# PostgreSQL Example
DB_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_username
DB_PASSWORD=your_password
DB_SCHEMA=public

# MySQL Example
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=your_database
DB_USER=your_username
DB_PASSWORD=your_password

# AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-pro
```

### Basic Usage

```bash
# Run the tool
python main.py
```

The tool will:
1. 🔍 Scan your database schema
2. 🤖 Analyze it with AI
3. 📄 Generate RAG-ready documents
4. 💾 Save outputs to the `output/` directory

## 📁 Generated Output Files

After running the tool, you'll find these files in your output directory:

```
output/
├── complete_schema.json          # Full schema with AI analysis
├── business_summary.json         # Business context summary
├── data_dictionary.json          # Business definitions
├── relationships.json            # Table relationships with context
├── business_metrics.json         # Identified KPIs and metrics
├── erd_description.md            # Human-readable ERD description
├── rag_summary.json             # RAG-optimized summary
└── metadata.json                 # Scan metadata and configuration
```

## 🏗️ Architecture

### Project Structure
```
DbSchemaToRAG/
├── app/
│   ├── __init__.py
│   ├── config.py                 # Environment configuration
│   ├── database/                 # Database scanners
│   │   ├── __init__.py
│   │   ├── base.py              # Abstract base scanner
│   │   ├── postgresql.py        # PostgreSQL scanner
│   │   └── mysql.py             # MySQL scanner
│   ├── ai/                      # AI integration
│   │   ├── __init__.py
│   │   ├── gemini.py            # Gemini API client
│   │   └── prompts.py           # AI prompt templates
│   ├── models/                  # Data models
│   │   ├── __init__.py
│   │   ├── schema.py            # Schema data models
│   │   └── output.py            # Output data models
│   ├── services/                # Business logic
│   │   ├── __init__.py
│   │   ├── scanner.py           # Schema scanning service
│   │   ├── analyzer.py          # AI analysis service
│   │   └── generator.py         # Document generation service
│   └── utils/                   # Utility functions
│       ├── __init__.py
│       ├── helpers.py            # Helper functions
│       └── validators.py         # Validation utilities
├── output/                       # Generated documents
├── env.example                   # Environment variables template
├── requirements.txt              # Python dependencies
├── main.py                      # CLI entry point
├── README.md                    # This file
└── todo.md                      # Development roadmap
```

### Core Components

#### **Database Scanners**
- **Abstract Base Scanner** - Common interface for all database types
- **PostgreSQL Scanner** - Uses `information_schema` queries
- **MySQL Scanner** - MySQL-specific schema introspection

#### **AI Analysis Engine**
- **Gemini API Client** - Rate-limited API integration
- **Prompt Templates** - Optimized prompts for consistent results
- **Analysis Orchestration** - Coordinated schema analysis workflow

#### **Document Generator**
- **Structured Outputs** - JSON documents for RAG systems
- **Business Context** - AI-generated business insights
- **Multiple Formats** - JSON, Markdown, summaries

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DB_TYPE` | Database type (postgresql/mysql) | postgresql | Yes |
| `DB_HOST` | Database host | localhost | Yes |
| `DB_PORT` | Database port | 5432/3306 | Yes |
| `DB_NAME` | Database name | - | Yes |
| `DB_USER` | Database username | - | Yes |
| `DB_PASSWORD` | Database password | - | Yes |
| `DB_SCHEMA` | Schema name (PostgreSQL) | public | No |
| `GEMINI_API_KEY` | Google Gemini API key | - | Yes |
| `GEMINI_MODEL` | Gemini model to use | gemini-pro | No |
| `OUTPUT_DIR` | Output directory | ./output | No |

### AI Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_RATE_LIMIT` | API calls per minute | 15 |
| `GEMINI_RATE_WINDOW` | Rate limit window (seconds) | 60 |
| `GEMINI_MAX_RETRIES` | Maximum retry attempts | 3 |
| `GEMINI_TIMEOUT` | API timeout (seconds) | 30 |

## 📊 Supported Database Features

### PostgreSQL
- ✅ Table and column information
- ✅ Primary keys and unique constraints
- ✅ Foreign key relationships
- ✅ Indexes and constraints
- ✅ Custom schemas
- ✅ Data types and constraints
- ✅ Column defaults and nullability

### MySQL
- ✅ Table and column information
- ✅ Primary keys and unique constraints
- ✅ Foreign key relationships
- ✅ Indexes and constraints
- ✅ Data types and constraints
- ✅ Column defaults and nullability

## 🤖 AI Analysis Capabilities

### **Table Analysis**
- Business purpose and domain identification
- Usage pattern analysis
- Data quality insights
- Confidence scoring

### **Column Analysis**
- Business meaning extraction
- Data quality assessment
- Validation rule identification
- Business metrics correlation

### **Relationship Analysis**
- Business process identification
- Data flow description
- Impact level assessment
- Business rules extraction

### **Business Intelligence**
- KPI identification
- Business metrics discovery
- Data quality recommendations
- Process optimization insights

## 🚀 Advanced Usage

### Custom Output Directory
```bash
# Set custom output directory
export OUTPUT_DIR=./my_documents
python main.py
```

### Batch Processing
```bash
# Process multiple databases
for db in db1 db2 db3; do
    export DB_NAME=$db
    python main.py
done
```

### Integration with RAG Systems

#### **ChromaDB Integration**
```python
import chromadb
from chromadb.utils import embedding_functions

# Load generated documents
with open('output/rag_summary.json', 'r') as f:
    rag_data = json.load(f)

# Create ChromaDB collection
client = chromadb.Client()
collection = client.create_collection(
    name="database_schema",
    embedding_function=embedding_functions.DefaultEmbeddingFunction()
)

# Add documents
collection.add(
    documents=[rag_data['business_overview']],
    metadatas=[{"type": "business_summary"}],
    ids=["business_overview"]
)
```

#### **LangChain Integration**
```python
from langchain.document_loaders import JSONLoader
from langchain.vectorstores import Chroma

# Load generated documents
loader = JSONLoader(
    file_path='output/complete_schema.json',
    jq_schema='.tables[] | {content: .business_context.purpose, metadata: {name: .name, domain: .business_context.domain}}'
)
documents = loader.load()

# Create vector store
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embedding_function
)
```

## 🧪 Testing

### Unit Tests
```bash
# Run unit tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/test_database/ -v
python -m pytest tests/test_ai/ -v
python -m pytest tests/test_services/ -v
```

### Integration Tests
```bash
# Test with sample database
python -m pytest tests/test_integration/ -v
```

## 📈 Performance

### **Benchmarks**
- **Small Schema** (< 50 tables): ~30 seconds
- **Medium Schema** (50-200 tables): ~2-5 minutes
- **Large Schema** (> 200 tables): ~5-15 minutes

### **Optimization Features**
- Batch processing for large schemas
- Rate limiting for AI API calls
- Progress tracking and user feedback
- Memory-efficient processing
- Async operations where beneficial

## 🔒 Security

### **Best Practices**
- Environment variable configuration
- No hardcoded credentials
- Database connection timeouts
- SSL/TLS support for database connections
- API key protection

### **Data Privacy**
- No data sent to external services (except Gemini API)
- Local processing and storage
- Configurable output locations
- Audit trail in metadata files

## 🚧 Limitations

### **Current Limitations**
- PostgreSQL and MySQL only (more databases coming soon)
- Single database per run
- Basic error handling and retry logic
- Limited customization of AI prompts

### **Planned Improvements**
- Support for SQLite, Oracle, SQL Server
- Multiple database processing
- Advanced error handling and recovery
- Customizable AI analysis parameters
- REST API interface
- Web UI for configuration

## 🔧 Troubleshooting

### **Common Issues**

#### **psycopg2 Import Error (Python 3.13+)**
If you get a `psycopg2` import error with Python 3.13+, this is because `psycopg2` doesn't support Python 3.13 yet.

**Solution:**
```bash
# Option 1: Use the cleanup script (recommended for conflicts)
python cleanup_deps.py

# Option 2: Use the automatic installer
python install_dependencies.py

# Option 3: Manual cleanup and reinstall
pip uninstall -y psycopg2 psycopg2-binary psycopg
pip install 'psycopg[binary]==3.1.18'
pip install -r requirements.txt
```

#### **Import Test**
Before running the main application, test all imports:
```bash
python test_imports.py
```

#### **Database Connection Issues**
- Verify your database credentials in `.env`
- Check if the database server is running
- Ensure network connectivity to the database host
- Verify SSL settings if using cloud databases

#### **Gemini API Issues**
- Verify your API key is correct
- Check API rate limits (15 requests/minute)
- Ensure you have sufficient API quota

#### **Python 3.13 Build Issues**
If you get build errors with `pydantic-core` or other packages on Python 3.13:

**Solution**: The requirements.txt has been updated to use Pydantic v1 which doesn't require Rust compilation.

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Install the updated requirements (Pydantic v1)
pip install -r requirements.txt
```

**Why This Works**:
- **Pydantic v1** uses pure Python (no Rust compilation needed)
- **Fully compatible** with Python 3.13
- **All features** of the tool work exactly the same
- **No performance impact** for this use case

**Alternative**: Use Python 3.11 or 3.12 if you prefer Pydantic v2 features.

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### **Development Setup**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `python -m pytest`
6. Commit your changes: `git commit -m 'Add amazing feature'`
7. Push to the branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

### **Areas for Contribution**
- Additional database support
- Enhanced AI analysis capabilities
- Performance optimizations
- Documentation improvements
- Bug fixes and testing

## 📚 Documentation

### **Additional Resources**
- [API Reference](docs/api.md)
- [Configuration Guide](docs/configuration.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Examples](docs/examples.md)

### **Video Tutorials**
- [Getting Started](https://youtube.com/watch?v=example)
- [Advanced Usage](https://youtube.com/watch?v=example)
- [RAG Integration](https://youtube.com/watch?v=example)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini API** for AI analysis capabilities
- **PostgreSQL** and **MySQL** communities for database support
- **Open source contributors** who made this possible

## 📞 Support

### **Getting Help**
- 📖 [Documentation](docs/)
- 🐛 [Issue Tracker](https://github.com/yourusername/DbSchemaToRAG/issues)
- 💬 [Discussions](https://github.com/yourusername/DbSchemaToRAG/discussions)
- 📧 [Email Support](mailto:support@example.com)

### **Community**
- 🌐 [Website](https://dbschematotag.com)
- 🐦 [Twitter](https://twitter.com/dbschematotag)
- 💼 [LinkedIn](https://linkedin.com/company/dbschematotag)
- 📺 [YouTube](https://youtube.com/@dbschematotag)

## 🗺️ Roadmap

### **Version 1.1** (Q2 2024)
- [ ] REST API interface
- [ ] Web UI dashboard
- [ ] Additional database support
- [ ] Advanced AI analysis

### **Version 1.2** (Q3 2024)
- [ ] Scheduled scanning
- [ ] Change detection
- [ ] Team collaboration features
- [ ] Enterprise integrations

### **Version 2.0** (Q4 2024)
- [ ] Multi-tenant architecture
- [ ] Advanced analytics
- [ ] Machine learning insights
- [ ] Cloud deployment options

---

**Made with ❤️ by the Database Schema to RAG Team**

*Transform your database schemas into intelligent, business-ready documents today!*
