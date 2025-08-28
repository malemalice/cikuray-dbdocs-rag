"""
Configuration management for the Database Schema to RAG tool.
"""

import os
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class DatabaseConfig:
    """Database connection configuration."""
    host: str
    port: int
    database: str
    username: str
    password: str
    database_type: str = "postgresql"  # Added missing attribute
    schema: str = "public"
    ssl_mode: str = "prefer"
    connection_timeout: int = 30
    query_timeout: int = 60


@dataclass
class GeminiConfig:
    """Gemini API configuration."""
    api_key: str
    model: str = "gemini-pro"
    max_retries: int = 3
    timeout: int = 30
    rate_limit: int = 15
    rate_window: int = 60
    
    @property
    def token_limits(self) -> dict:
        """Get token limits for the configured model."""
        limits = {
            "gemini-pro": {
                "input": 30720,
                "output": 8192,
                "safe_input": 25000,  # Leave room for response
                "safe_output": 7000
            },
            "gemini-pro-vision": {
                "input": 30720,
                "output": 8192,
                "safe_input": 25000,
                "safe_output": 7000
            },
            "gemini-1.5-pro": {
                "input": 1048576,  # 1M tokens
                "output": 8192,
                "safe_input": 1000000,
                "safe_output": 7000
            },
            "gemini-1.5-flash": {
                "input": 1048576,  # 1M tokens
                "output": 8192,
                "safe_input": 1000000,
                "safe_output": 7000
            }
        }
        return limits.get(self.model, limits["gemini-pro"])


@dataclass
class OutputConfig:
    """Output configuration."""
    directory: str = "./output"
    include_metadata: bool = True
    timestamp_format: str = "%Y%m%d_%H%M%S"


@dataclass
class Config:
    """Main configuration class."""
    database: DatabaseConfig
    gemini: GeminiConfig
    output: OutputConfig
    log_level: str = "INFO"
    batch_size: int = 10

    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables."""
        db_type = os.getenv("DB_TYPE", "postgresql")
        
        # Database configuration
        database = DatabaseConfig(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432" if db_type == "postgresql" else "3306")),
            database=os.getenv("DB_NAME", ""),
            username=os.getenv("DB_USER", ""),
            password=os.getenv("DB_PASSWORD", ""),
            database_type=db_type,  # Set the database type
            schema=os.getenv("DB_SCHEMA", "public" if db_type == "postgresql" else ""),
            ssl_mode=os.getenv("DB_SSL_MODE", "prefer"),
            connection_timeout=int(os.getenv("DB_CONNECTION_TIMEOUT", "30")),
            query_timeout=int(os.getenv("DB_QUERY_TIMEOUT", "60"))
        )
        
        # Gemini API configuration
        gemini = GeminiConfig(
            api_key=os.getenv("GEMINI_API_KEY", ""),
            model=os.getenv("GEMINI_MODEL", "gemini-pro"),
            max_retries=int(os.getenv("GEMINI_MAX_RETRIES", "3")),
            timeout=int(os.getenv("GEMINI_TIMEOUT", "30")),
            rate_limit=int(os.getenv("GEMINI_RATE_LIMIT", "15")),
            rate_window=int(os.getenv("GEMINI_RATE_WINDOW", "60"))
        )
        
        # Output configuration
        output = OutputConfig(
            directory=os.getenv("OUTPUT_DIR", "./output"),
            include_metadata=os.getenv("OUTPUT_INCLUDE_METADATA", "true").lower() == "true",
            timestamp_format=os.getenv("OUTPUT_TIMESTAMP_FORMAT", "%Y%m%d_%H%M%S")
        )
        
        return cls(
            database=database,
            gemini=gemini,
            output=output,
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            batch_size=int(os.getenv("BATCH_SIZE", "10"))
        )

    def validate(self) -> None:
        """Validate configuration values."""
        if not self.database.host:
            raise ValueError("Database host is required")
        if not self.database.database:
            raise ValueError("Database name is required")
        if not self.database.username:
            raise ValueError("Database username is required")
        if not self.database.password:
            raise ValueError("Database password is required")
        if not self.gemini.api_key:
            raise ValueError("Gemini API key is required")
        
        # Validate database-specific settings
        if self.database.schema == "" and self.database.port == 3306:  # MySQL
            raise ValueError("MySQL requires a database name (not schema)")
        if self.database.schema == "" and self.database.port == 5432:  # PostgreSQL
            self.database.schema = "public"  # Set default schema for PostgreSQL
