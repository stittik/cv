"""
Configuration management using Pydantic Settings
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Environment
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    # API Configuration
    API_HOST: str = Field(default="0.0.0.0", env="API_HOST")
    API_PORT: int = Field(default=8000, env="API_PORT")
    API_WORKERS: int = Field(default=4, env="API_WORKERS")
    API_RELOAD: bool = Field(default=True, env="API_RELOAD")
    
    # Security
    SECRET_KEY: str = Field(default="change-me-in-production", env="SECRET_KEY")
    JWT_SECRET_KEY: str = Field(default="change-me-in-production", env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_EXPIRATION_MINUTES: int = Field(default=30, env="JWT_EXPIRATION_MINUTES")
    ENCRYPTION_KEY: str = Field(default="change-me-32-bytes-encryption", env="ENCRYPTION_KEY")
    
    # LLM API Keys
    OPENAI_API_KEY: str = Field(default="", env="OPENAI_API_KEY")
    ANTHROPIC_API_KEY: str = Field(default="", env="ANTHROPIC_API_KEY")
    GOOGLE_API_KEY: str = Field(default="", env="GOOGLE_API_KEY")
    XAI_API_KEY: str = Field(default="", env="XAI_API_KEY")
    
    # LLM Configuration
    DEFAULT_LLM_PROVIDER: str = Field(default="anthropic", env="DEFAULT_LLM_PROVIDER")
    DEFAULT_MODEL: str = Field(default="claude-3-opus-20240229", env="DEFAULT_MODEL")
    LLM_TEMPERATURE: float = Field(default=0.3, env="LLM_TEMPERATURE")
    LLM_MAX_TOKENS: int = Field(default=2048, env="LLM_MAX_TOKENS")
    
    # Daily.co Video Call
    DAILY_API_KEY: str = Field(default="", env="DAILY_API_KEY")
    DAILY_DOMAIN: str = Field(default="", env="DAILY_DOMAIN")
    DAILY_ROOM_EXPIRY_MINUTES: int = Field(default=30, env="DAILY_ROOM_EXPIRY_MINUTES")
    
    # iProov Liveness Detection
    IPROOV_API_KEY: str = Field(default="", env="IPROOV_API_KEY")
    IPROOV_SECRET: str = Field(default="", env="IPROOV_SECRET")
    IPROOV_BASE_URL: str = Field(default="https://eu.rp.secure.iproov.me/api/v2", env="IPROOV_BASE_URL")
    IPROOV_ASSURANCE_TYPE: str = Field(default="genuine_presence", env="IPROOV_ASSURANCE_TYPE")
    
    # Pindrop Voice Biometrics
    PINDROP_API_KEY: str = Field(default="", env="PINDROP_API_KEY")
    PINDROP_API_SECRET: str = Field(default="", env="PINDROP_API_SECRET")
    PINDROP_BASE_URL: str = Field(default="https://api.pindrop.com/v1", env="PINDROP_BASE_URL")
    
    # Deepgram Speech-to-Text
    DEEPGRAM_API_KEY: str = Field(default="", env="DEEPGRAM_API_KEY")
    DEEPGRAM_MODEL: str = Field(default="nova-2", env="DEEPGRAM_MODEL")
    DEEPGRAM_LANGUAGE: str = Field(default="en-IN", env="DEEPGRAM_LANGUAGE")
    
    # AssemblyAI
    ASSEMBLYAI_API_KEY: str = Field(default="", env="ASSEMBLYAI_API_KEY")
    
    # Hashicorp Vault
    VAULT_ADDR: str = Field(default="http://localhost:8200", env="VAULT_ADDR")
    VAULT_TOKEN: str = Field(default="", env="VAULT_TOKEN")
    VAULT_NAMESPACE: str = Field(default="anti-fraud", env="VAULT_NAMESPACE")
    VAULT_SECRET_PATH: str = Field(default="secret/data/questions", env="VAULT_SECRET_PATH")
    VAULT_KV_VERSION: int = Field(default=2, env="VAULT_KV_VERSION")
    
    # PostgreSQL
    POSTGRES_HOST: str = Field(default="localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(default=5432, env="POSTGRES_PORT")
    POSTGRES_DB: str = Field(default="antifraud", env="POSTGRES_DB")
    POSTGRES_USER: str = Field(default="antifraud_user", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field(default="password", env="POSTGRES_PASSWORD")
    POSTGRES_POOL_SIZE: int = Field(default=20, env="POSTGRES_POOL_SIZE")
    POSTGRES_MAX_OVERFLOW: int = Field(default=10, env="POSTGRES_MAX_OVERFLOW")
    DATABASE_URL: str = Field(default="", env="DATABASE_URL")
    
    # MongoDB
    MONGODB_HOST: str = Field(default="localhost", env="MONGODB_HOST")
    MONGODB_PORT: int = Field(default=27017, env="MONGODB_PORT")
    MONGODB_DB: str = Field(default="antifraud", env="MONGODB_DB")
    MONGODB_USER: str = Field(default="antifraud_user", env="MONGODB_USER")
    MONGODB_PASSWORD: str = Field(default="password", env="MONGODB_PASSWORD")
    MONGODB_URL: str = Field(default="", env="MONGODB_URL")
    
    # Redis
    REDIS_HOST: str = Field(default="localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(default=6379, env="REDIS_PORT")
    REDIS_DB: int = Field(default=0, env="REDIS_DB")
    REDIS_PASSWORD: str = Field(default="", env="REDIS_PASSWORD")
    REDIS_URL: str = Field(default="", env="REDIS_URL")
    REDIS_CACHE_TTL: int = Field(default=3600, env="REDIS_CACHE_TTL")
    
    # Celery
    CELERY_BROKER_URL: str = Field(default="", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="", env="CELERY_RESULT_BACKEND")
    
    # LangSmith
    LANGSMITH_API_KEY: str = Field(default="", env="LANGSMITH_API_KEY")
    LANGSMITH_PROJECT: str = Field(default="anti-fraud-video-agent", env="LANGSMITH_PROJECT")
    LANGSMITH_ENDPOINT: str = Field(default="https://api.smith.langchain.com", env="LANGSMITH_ENDPOINT")
    LANGSMITH_TRACING: bool = Field(default=True, env="LANGSMITH_TRACING")
    
    # Prometheus
    PROMETHEUS_ENABLED: bool = Field(default=True, env="PROMETHEUS_ENABLED")
    PROMETHEUS_PORT: int = Field(default=9090, env="PROMETHEUS_PORT")
    
    # Sentry
    SENTRY_DSN: str = Field(default="", env="SENTRY_DSN")
    SENTRY_ENVIRONMENT: str = Field(default="development", env="SENTRY_ENVIRONMENT")
    SENTRY_TRACES_SAMPLE_RATE: float = Field(default=1.0, env="SENTRY_TRACES_SAMPLE_RATE")
    
    # Transaction Configuration
    MIN_VERIFICATION_AMOUNT: int = Field(default=50000, env="MIN_VERIFICATION_AMOUNT")
    VERIFICATION_TIMEOUT_SECONDS: int = Field(default=25, env="VERIFICATION_TIMEOUT_SECONDS")
    MAX_CONCURRENT_VERIFICATIONS: int = Field(default=1000, env="MAX_CONCURRENT_VERIFICATIONS")
    
    # Agent Configuration
    LIVENESS_CONFIDENCE_THRESHOLD: float = Field(default=0.95, env="LIVENESS_CONFIDENCE_THRESHOLD")
    FACE_MATCH_CONFIDENCE_THRESHOLD: float = Field(default=0.95, env="FACE_MATCH_CONFIDENCE_THRESHOLD")
    VOICE_MATCH_CONFIDENCE_THRESHOLD: float = Field(default=0.90, env="VOICE_MATCH_CONFIDENCE_THRESHOLD")
    SECRET_QA_MATCH_THRESHOLD: float = Field(default=0.85, env="SECRET_QA_MATCH_THRESHOLD")
    INTENT_CONFIDENCE_THRESHOLD: float = Field(default=0.90, env="INTENT_CONFIDENCE_THRESHOLD")
    
    # Parallel Execution
    AGENT_PARALLEL_EXECUTION: bool = Field(default=True, env="AGENT_PARALLEL_EXECUTION")
    AGENT_TIMEOUT_SECONDS: int = Field(default=20, env="AGENT_TIMEOUT_SECONDS")
    
    # HITL
    HITL_ENABLED: bool = Field(default=True, env="HITL_ENABLED")
    HITL_CONFIDENCE_THRESHOLD: float = Field(default=0.95, env="HITL_CONFIDENCE_THRESHOLD")
    HITL_ESCALATION_TIMEOUT_SECONDS: int = Field(default=300, env="HITL_ESCALATION_TIMEOUT_SECONDS")
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    RATE_LIMIT_PER_MINUTE: int = Field(default=100, env="RATE_LIMIT_PER_MINUTE")
    RATE_LIMIT_PER_HOUR: int = Field(default=1000, env="RATE_LIMIT_PER_HOUR")
    
    # CORS
    CORS_ORIGINS: List[str] = Field(default=["http://localhost:3000", "http://localhost:3001"], env="CORS_ORIGINS")
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")
    CORS_ALLOW_METHODS: str = Field(default="GET,POST,PUT,DELETE,OPTIONS", env="CORS_ALLOW_METHODS")
    CORS_ALLOW_HEADERS: str = Field(default="*", env="CORS_ALLOW_HEADERS")
    
    # File Storage
    UPLOAD_DIR: str = Field(default="/tmp/antifraud/uploads", env="UPLOAD_DIR")
    MAX_UPLOAD_SIZE_MB: int = Field(default=50, env="MAX_UPLOAD_SIZE_MB")
    
    # Audit Logging
    AUDIT_LOG_ENABLED: bool = Field(default=True, env="AUDIT_LOG_ENABLED")
    AUDIT_LOG_RETENTION_DAYS: int = Field(default=365, env="AUDIT_LOG_RETENTION_DAYS")
    
    # Feature Flags
    FEATURE_ISO8583_SUPPORT: bool = Field(default=True, env="FEATURE_ISO8583_SUPPORT")
    FEATURE_SYNTHETIC_DATA_TRAINING: bool = Field(default=True, env="FEATURE_SYNTHETIC_DATA_TRAINING")
    FEATURE_ADMIN_DASHBOARD: bool = Field(default=True, env="FEATURE_ADMIN_DASHBOARD")
    
    # Model Paths
    LIVENESS_MODEL_PATH: str = Field(default="/models/liveness/model.onnx", env="LIVENESS_MODEL_PATH")
    FACE_RECOGNITION_MODEL_PATH: str = Field(default="/models/face/model.pkl", env="FACE_RECOGNITION_MODEL_PATH")
    VOICE_MODEL_PATH: str = Field(default="/models/voice/model.pt", env="VOICE_MODEL_PATH")
    
    # Webhook Configuration
    WEBHOOK_RETRY_ATTEMPTS: int = Field(default=3, env="WEBHOOK_RETRY_ATTEMPTS")
    WEBHOOK_RETRY_DELAY_SECONDS: int = Field(default=5, env="WEBHOOK_RETRY_DELAY_SECONDS")
    WEBHOOK_TIMEOUT_SECONDS: int = Field(default=10, env="WEBHOOK_TIMEOUT_SECONDS")
    
    # Testing
    TEST_MODE: bool = Field(default=False, env="TEST_MODE")
    MOCK_EXTERNAL_APIS: bool = Field(default=False, env="MOCK_EXTERNAL_APIS")
    
    @validator("DATABASE_URL", pre=True, always=True)
    def assemble_db_url(cls, v, values):
        if v:
            return v
        return f"postgresql+asyncpg://{values.get('POSTGRES_USER')}:{values.get('POSTGRES_PASSWORD')}@{values.get('POSTGRES_HOST')}:{values.get('POSTGRES_PORT')}/{values.get('POSTGRES_DB')}"
    
    @validator("MONGODB_URL", pre=True, always=True)
    def assemble_mongo_url(cls, v, values):
        if v:
            return v
        user = values.get('MONGODB_USER')
        password = values.get('MONGODB_PASSWORD')
        host = values.get('MONGODB_HOST')
        port = values.get('MONGODB_PORT')
        db = values.get('MONGODB_DB')
        if user and password:
            return f"mongodb://{user}:{password}@{host}:{port}/{db}"
        return f"mongodb://{host}:{port}/{db}"
    
    @validator("REDIS_URL", pre=True, always=True)
    def assemble_redis_url(cls, v, values):
        if v:
            return v
        password = values.get('REDIS_PASSWORD')
        host = values.get('REDIS_HOST')
        port = values.get('REDIS_PORT')
        db = values.get('REDIS_DB')
        if password:
            return f"redis://:{password}@{host}:{port}/{db}"
        return f"redis://{host}:{port}/{db}"
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
