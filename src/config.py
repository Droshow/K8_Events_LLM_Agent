"""Configuration management"""

import os
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # Database
    database_type: Literal["clickhouse", "postgresql"] = "clickhouse"
    clickhouse_host: str = "localhost"
    clickhouse_port: int = 8123
    clickhouse_user: str = "default"
    clickhouse_password: str = ""
    clickhouse_database: str = "k8s_events"
    
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = ""
    postgres_database: str = "k8s_events"
    
    # LLM
    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    llm_model: str = "gpt-4-turbo-preview"
    
    # Kubernetes
    kubeconfig: str = os.path.expanduser("~/.kube/config")
    k8s_namespace: str = "default"
    
    # Agent
    agent_verbose: bool = True
    agent_max_iterations: int = 10
    
    # Collector
    collector_interval: int = 60
    event_retention_days: int = 7
    
    @property
    def database_url(self) -> str:
        """Get database connection URL"""
        if self.database_type == "clickhouse":
            return f"clickhouse://{self.clickhouse_user}:{self.clickhouse_password}@{self.clickhouse_host}:{self.clickhouse_port}/{self.clickhouse_database}"
        else:
            return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}"


# Global settings instance
settings = Settings()
