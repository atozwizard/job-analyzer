"""
Solar LLM API Configuration

Solar LLM API 키 설정 및 실제 LLM 추론으로 전환하는 설정 파일입니다.
"""

# Solar LLM API 설정
SOLAR_API_KEY = "your_solar_llm_api_key_here"
SOLAR_API_BASE_URL = "https://api.solar-llm.com/v1"
SOLAR_API_TIMEOUT = 30  # 초

# 임베딩 API 설정
EMBEDDING_API_KEY = "your_embedding_api_key_here"
EMBEDDING_API_BASE_URL = "https://api.solar-llm.com/v1/embeddings"

# 추론 모델 설정
MODEL_CONFIG = {
    "page_analyzer": {
        "model": "solar-llm-3.5-turbo",
        "temperature": 0.3,
        "max_tokens": 1500,
    },
    "company_competency_builder": {
        "model": "solar-llm-3.5-turbo",
        "temperature": 0.2,
        "max_tokens": 2000,
    },
    "jd_analyzer": {
        "model": "solar-llm-3.5-turbo",
        "temperature": 0.3,
        "max_tokens": 1500,
    },
    "gap_analyzer": {
        "model": "solar-llm-3.5-turbo",
        "temperature": 0.2,
        "max_tokens": 1000,
    },
}

# 추론 설정
INFERENCE_CONFIG = {
    "max_pages": 50,  # 최대 페이지 수
    "max_depth": 3,  # 최대 크롤링 깊이
    "batch_size": 5,  # 배치 크기
    "retry_count": 3,  # 재시도 횟수
    "timeout": 300,  # 전체 프로세스 타임아웃 (초)
}

# 신뢰도 점수 가중치
CONFIDENCE_WEIGHTS = {
    "skill_match": 0.4,
    "context_length": 0.3,
    "source_reliability": 0.2,
    "temporal_factor": 0.1,
}

# 기술 스택 분류 기준
TECH_CATEGORIES = {
    "backend": [
        "python",
        "java",
        "javascript",
        "nodejs",
        "django",
        "flask",
        "spring",
        "fastapi",
    ],
    "frontend": ["react", "vue", "angular", "typescript", "html", "css", "javascript"],
    "mobile": ["ios", "android", "swift", "kotlin", "react native", "flutter"],
    "devops": ["docker", "kubernetes", "jenkins", "gitlab ci", "aws", "gcp", "azure"],
    "data": [
        "sql",
        "nosql",
        "mongodb",
        "postgresql",
        "mysql",
        "redis",
        "elasticsearch",
    ],
    "ai_ml": [
        "machine learning",
        "deep learning",
        "tensorflow",
        "pytorch",
        "scikit-learn",
        "nlp",
    ],
    "infrastructure": ["linux", "networking", "security", "system administration"],
    "collaboration": ["git", "github", "agile", "scrum", "code review"],
}

# 역할 분류 기준
ROLE_CATEGORIES = [
    "backend developer",
    "frontend developer",
    "fullstack developer",
    "devops engineer",
    "site reliability engineer",
    "sre",
    "data engineer",
    "data scientist",
    "machine learning engineer",
    "ai engineer",
    "software architect",
    "technical lead",
    "engineering manager",
    "quality assurance",
    "qa engineer",
    "test engineer",
    "security engineer",
    "cloud engineer",
    "infrastructure engineer",
    "mobile developer",
]

# 벡터DB 설정
VECTORDB_CONFIG = {
    "provider": "pinecone",  # pinecone, qdrant, chroma
    "embedding_dim": 1536,
    "similarity_metric": "cosine",
    "index_name": "job-analyzer-vector-db",
    "environment": "us-east1-gcp",
}

# 로그 설정
LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR
    "file": "job_analyzer.log",
    "max_size": 10 * 1024 * 1024,  # 10MB
    "backup_count": 5,
}

# 캐시 설정
CACHE_CONFIG = {
    "enabled": True,
    "max_size": 1000,  # 최대 캐시 항목 수
    "ttl": 3600,  # 캐시 TTL (초)
    "redis_url": "redis://localhost:6379",
}

# 모니터링 설정
MONITORING_CONFIG = {
    "enabled": True,
    "api_key": "your_monitoring_api_key",
    "endpoint": "https://monitoring.example.com/api",
    "interval": 60,  # 모니터링 간격 (초)
}

# 오류 처리 설정
ERROR_HANDLING_CONFIG = {
    "max_retries": 3,
    "retry_delay": 2,  # 초
    "fallback_model": "solar-llm-3.5-turbo",
    "alert_threshold": 5,  # 연속 오류 임계값
}

# 성능 최적화 설정
PERFORMANCE_CONFIG = {
    "parallel_requests": 5,
    "batch_processing": True,
    "async_mode": True,
    "connection_pool_size": 10,
}

# 보안 설정
SECURITY_CONFIG = {
    "api_key_encryption": True,
    "rate_limit": 100,  # 분당 요청 수
    "ip_whitelist": ["127.0.0.1", "::1"],
    "cors_origins": ["http://localhost:3000", "https://yourdomain.com"],
}

# 개발 환경 설정
DEVELOPMENT_CONFIG = {
    "debug_mode": False,
    "mock_api": False,
    "test_data": True,
    "verbose_logging": False,
}

# 배포 환경 설정
DEPLOYMENT_CONFIG = {
    "environment": "production",  # development, staging, production
    "region": "us-east1",
    "instance_count": 2,
    "auto_scaling": True,
    "max_instances": 10,
}

# 데이터 프라이버시 설정
DATA_PRIVACY_CONFIG = {
    "anonymize_data": True,
    "data_retention": "30d",  # 데이터 보존 기간
    "gdpr_compliance": True,
    "data_encryption": True,
}

# 백업 설정
BACKUP_CONFIG = {
    "enabled": True,
    "schedule": "0 2 * * *",  # 매일 02:00
    "retention_days": 30,
    "storage": "gs://your-backup-bucket",
}

# 알림 설정
NOTIFICATION_CONFIG = {
    "email_notifications": True,
    "slack_webhook": "https://hooks.slack.com/services/your/webhook",
    "pagerduty_integration": True,
    "sms_notifications": False,
}

# 확장성 설정
SCALABILITY_CONFIG = {
    "load_balancing": True,
    "circuit_breaker": True,
    "bulkhead_isolation": True,
    "retry_with_exponential_backoff": True,
}

# 문서화 설정
DOCUMENTATION_CONFIG = {
    "swagger_enabled": True,
    "openapi_spec": "/api/docs",
    "redoc_enabled": True,
    "markdown_docs": "./docs",
}

# 테스트 설정
TESTING_CONFIG = {
    "unit_test_coverage": 80,
    "integration_test_enabled": True,
    "e2e_test_enabled": True,
    "mock_data_for_tests": True,
}

# 로컬 개발 설정
LOCAL_DEV_CONFIG = {
    "debug_mode": True,
    "mock_api_responses": True,
    "test_data": True,
    "verbose_output": True,
}

# 프로덕션 설정
PRODUCTION_CONFIG = {
    "debug_mode": False,
    "mock_api_responses": False,
    "test_data": False,
    "verbose_output": False,
}

# 환경별 설정
ENVIRONMENT_CONFIG = {
    "development": LOCAL_DEV_CONFIG,
    "staging": {
        "debug_mode": False,
        "mock_api_responses": False,
        "test_data": False,
        "verbose_output": False,
    },
    "production": PRODUCTION_CONFIG,
}

# 기본 설정 로드
import os

current_env = os.getenv("APP_ENV", "development")
current_config = ENVIRONMENT_CONFIG.get(current_env, DEVELOPMENT_CONFIG)

# 설정 병합
for key, value in current_config.items():
    globals()[key.upper()] = value

print(f"🚀 Loaded {current_env.upper()} configuration")
