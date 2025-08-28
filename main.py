#!/usr/bin/env python3
"""
Database Schema to RAG Tool - Main CLI Entry Point

A Python tool that automatically scans database schemas, analyzes them using AI,
and generates RAG-ready JSON documents.
"""

import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.config import Config
from app.services.scanner import SchemaScannerService
from app.services.analyzer import SchemaAnalyzerService
from app.services.generator import DocumentGeneratorService
from app.utils.validators import validate_database_config
from app.utils.helpers import create_output_directory


def main():
    """Main CLI entry point."""
    try:
        print("🚀 Database Schema to RAG Tool")
        print("=" * 50)
        
        # Load configuration from environment variables
        print("📋 Loading configuration...")
        config = Config.from_env()
        
        # Validate configuration
        print("✅ Validating configuration...")
        validation_errors = validate_database_config(config.database)
        if validation_errors:
            print("❌ Configuration validation failed:")
            for error in validation_errors:
                print(f"   - {error}")
            sys.exit(1)
        
        # Validate Gemini API key
        if not config.gemini.api_key or config.gemini.api_key == "your_api_key_here":
            print("❌ Gemini API key not configured. Please set GEMINI_API_KEY environment variable.")
            sys.exit(1)
        
        print("✅ Configuration validated successfully")
        print(f"🔗 Database: {config.database.database_type}://{config.database.host}:{config.database.port}/{config.database.database}")
        print(f"📁 Output Directory: {config.output.directory}")
        
        # Create output directory
        output_dir = create_output_directory(config.output.directory)
        print(f"📂 Created output directory: {output_dir}")
        
        # Initialize scanner service
        print("🔧 Initializing scanner service...")
        scanner_service = SchemaScannerService(config)
        
        # Scan database schema
        print("🔍 Starting database schema scan...")
        schema = scanner_service.scan_schema()
        
        # Validate scanned schema
        print("✅ Validating scanned schema...")
        validation_results = scanner_service.validate_schema(schema)
        
        if validation_results["warnings"]:
            print("⚠️  Schema validation warnings:")
            for warning in validation_results["warnings"][:5]:  # Show first 5 warnings
                print(f"   - {warning}")
            if len(validation_results["warnings"]) > 5:
                print(f"   ... and {len(validation_results["warnings"]) - 5} more warnings")
        
        # Initialize AI analyzer service
        print("🤖 Initializing AI analyzer service...")
        analyzer_service = SchemaAnalyzerService(config)
        
        # Perform AI analysis
        print("🧠 Starting AI-powered schema analysis...")
        analysis_results = analyzer_service.analyze_schema(schema)
        
        # Generate schema summary
        print("📊 Generating schema summary...")
        summary = scanner_service.get_schema_summary(schema)
        
        # Initialize document generator service
        print("📄 Initializing document generator service...")
        generator_service = DocumentGeneratorService(output_dir)
        
        # Generate RAG-ready documents
        print("📚 Generating RAG-ready documents...")
        generated_files = generator_service.generate_rag_ready_documents(schema, analysis_results)
        
        # Get analysis summary
        analysis_summary = analyzer_service.get_analysis_summary()
        
        # Print final summary
        print("\n" + "=" * 50)
        print("🎉 Complete analysis completed successfully!")
        print(f"📋 Tables: {schema.total_tables}")
        print(f"📊 Columns: {schema.total_columns}")
        print(f"🔗 Relationships: {schema.total_relationships}")
        print(f"🤖 AI Analysis: {analysis_summary.get('total_tables_analyzed', 0)} tables analyzed")
        print(f"📁 Output Directory: {output_dir}")
        print(f"⏱️  Scan Duration: {schema.scan_duration_seconds:.2f} seconds")
        print(f"🧠 AI Analysis Duration: {analysis_summary.get('analysis_duration', 0):.2f} seconds")
        print("=" * 50)
        
        print("\n📝 Generated files:")
        print("1. complete_schema.json - Full schema with AI analysis")
        print("2. business_summary.json - Business context summary")
        print("3. data_dictionary.json - Business definitions")
        print("4. relationships.json - Table relationships with business context")
        print("5. business_metrics.json - Identified KPIs and metrics")
        print("6. erd_description.md - Human-readable ERD description")
        print("7. rag_summary.json - RAG-optimized summary")
        print("8. metadata.json - Scan and analysis metadata")
        
        print(f"\n📁 All files saved to: {output_dir}")
        print("\n🚀 Ready for RAG integration!")
        
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
