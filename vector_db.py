"""
VectorDB Generation Module

벡터DB 생성 모듈로 기업 요구역량 벡터DB를 생성하고 Pinecone/Qdrant/Chroma에 저장합니다.

핵심 기능:
- 기업 요구역량 벡터DB JSON 생성
- Pinecone/Qdrant/Chroma 연동
- 벡터 임베딩 생성 및 저장
- 벡터DB 쿼리 및 검색
"""

import json
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import hashlib


# 벡터DB 스키마
@dataclass
class VectorChunk:
    """벡터DB 청크 단위"""

    text: str
    source: str
    skill_tag: str
    importance: float
    embedding: List[float]
    chunk_id: str
    metadata: Dict[str, str]

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class VectorDBConfig:
    """벡터DB 설정"""

    provider: str  # pinecone, qdrant, chroma
    api_key: str
    environment: str
    index_name: str
    embedding_dim: int
    similarity_metric: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class VectorDBResult:
    """벡터DB 생성 결과"""

    company: str
    total_chunks: int
    total_vectors: int
    index_name: str
    creation_date: str
    metadata: Dict[str, str]

    def to_dict(self) -> Dict:
        return asdict(self)


class VectorDBGenerator:
    """벡터DB 생성기"""

    def __init__(self, config: VectorDBConfig):
        self.config = config
        self.chunks = []
        self.vector_map = {}

        # 임베딩 모델 설정 (실제 구현 시 Solar Embeddings 연동)
        self.embedding_dim = config.embedding_dim
        self.embedding_model = self._initialize_embedding_model()

    def _initialize_embedding_model(self):
        """임베딩 모델 초기화"""
        # 실제 구현 시 Solar Embeddings 연동
        # 여기서는 테스트용 랜덤 임베딩 생성
        print(f"🔧 Initializing embedding model with {self.embedding_dim} dimensions")
        return self._generate_random_embedding

    def _generate_random_embedding(self, text: str) -> List[float]:
        """테스트용 랜덤 임베딩 생성"""
        # 실제 구현 시 Solar Embeddings API 호출
        np.random.seed(hash(text) % 1000)  # 동일한 텍스트에 대해 동일한 임베딩
        return np.random.rand(self.embedding_dim).tolist()

    def _generate_chunk_id(self, text: str, source: str) -> str:
        """청크 ID 생성"""
        hash_input = f"{text}_{source}"
        return hashlib.md5(hash_input.encode()).hexdigest()

    def create_vector_chunks(
        self, company_data: Dict, source_type: str
    ) -> List[VectorChunk]:
        """벡터 청크 생성"""
        chunks = []

        # 회사 이름으로 기본 청크 생성
        company_chunk = VectorChunk(
            text=f"Company: {company_data.get('company', 'Unknown Company')}",
            source=source_type,
            skill_tag="company",
            importance=1.0,
            embedding=self.embedding_model(
                f"Company: {company_data.get('company', 'Unknown Company')}"
            ),
            chunk_id=self._generate_chunk_id(
                f"Company: {company_data.get('company', 'Unknown Company')}",
                source_type,
            ),
            metadata={
                "company": company_data.get("company", "Unknown Company"),
                "type": "company_info",
            },
        )
        chunks.append(company_chunk)

        # 산업 정보 청크
        if company_data.get("industry"):
            industry_chunk = VectorChunk(
                text=f"Industry: {company_data.get('industry', 'Unknown Industry')}",
                source=source_type,
                skill_tag="industry",
                importance=0.9,
                embedding=self.embedding_model(
                    f"Industry: {company_data.get('industry', 'Unknown Industry')}"
                ),
                chunk_id=self._generate_chunk_id(
                    f"Industry: {company_data.get('industry', 'Unknown Industry')}",
                    source_type,
                ),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "industry_info",
                },
            )
            chunks.append(industry_chunk)

        # 요구 기술 청크
        required_skills = company_data.get("real_required_skills", [])
        for i, skill in enumerate(required_skills[:5]):  # 상위 5개 기술만
            skill_text = f"Required Skill: {skill.get('skill', 'Unknown Skill')} - Level: {skill.get('level', 'Unknown')}"
            skill_chunk = VectorChunk(
                text=skill_text,
                source=source_type,
                skill_tag="required_skill",
                importance=0.8 - (i * 0.1),  # 중요도 순으로 감소
                embedding=self.embedding_model(skill_text),
                chunk_id=self._generate_chunk_id(skill_text, source_type),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "required_skill",
                    "skill": skill.get("skill", "Unknown"),
                },
            )
            chunks.append(skill_chunk)

        # 핵심 역할 청크
        core_roles = company_data.get("core_roles", [])
        for i, role in enumerate(core_roles[:3]):  # 상위 3개 역할
            role_text = f"Core Role: {role}"
            role_chunk = VectorChunk(
                text=role_text,
                source=source_type,
                skill_tag="core_role",
                importance=0.7 - (i * 0.1),
                embedding=self.embedding_model(role_text),
                chunk_id=self._generate_chunk_id(role_text, source_type),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "core_role",
                    "role": role,
                },
            )
            chunks.append(role_chunk)

        # 아키텍처 초점 청크
        architecture_focus = company_data.get("architecture_focus", [])
        for i, arch in enumerate(architecture_focus[:3]):  # 상위 3개 아키텍처
            arch_text = f"Architecture Focus: {arch}"
            arch_chunk = VectorChunk(
                text=arch_text,
                source=source_type,
                skill_tag="architecture",
                importance=0.6 - (i * 0.1),
                embedding=self.embedding_model(arch_text),
                chunk_id=self._generate_chunk_id(arch_text, source_type),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "architecture_focus",
                    "architecture": arch,
                },
            )
            chunks.append(arch_chunk)

        # 기술 중요도 청크
        tech_priority = company_data.get("tech_priority", [])
        for i, tech in enumerate(tech_priority[:5]):  # 상위 5개 기술
            tech_text = f"Tech Priority: {tech}"
            tech_chunk = VectorChunk(
                text=tech_text,
                source=source_type,
                skill_tag="tech_priority",
                importance=0.5 - (i * 0.1),
                embedding=self.embedding_model(tech_text),
                chunk_id=self._generate_chunk_id(tech_text, source_type),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "tech_priority",
                    "technology": tech,
                },
            )
            chunks.append(tech_chunk)

        # 소스 URL 청크
        source_urls = company_data.get("source_urls", [])
        for i, url in enumerate(source_urls[:3]):  # 상위 3개 URL
            url_text = f"Source URL: {url}"
            url_chunk = VectorChunk(
                text=url_text,
                source=source_type,
                skill_tag="source_url",
                importance=0.4 - (i * 0.1),
                embedding=self.embedding_model(url_text),
                chunk_id=self._generate_chunk_id(url_text, source_type),
                metadata={
                    "company": company_data.get("company", "Unknown Company"),
                    "type": "source_url",
                    "url": url,
                },
            )
            chunks.append(url_chunk)

        return chunks

    def generate_company_vectors(self, company_data: Dict) -> List[VectorChunk]:
        """기업 벡터 생성"""
        print(
            f"🔄 Generating vectors for {company_data.get('company', 'Unknown Company')}"
        )

        # 모든 소스에서 벡터 생성
        all_chunks = []

        # 기업 요구역량에서 청크 생성
        if company_data:
            company_chunks = self.create_vector_chunks(
                company_data, "company_requirements"
            )
            all_chunks.extend(company_chunks)

        print(f"✅ Generated {len(all_chunks)} vector chunks")
        return all_chunks

    def save_to_json(
        self, chunks: List[VectorChunk], output_dir: str = "./vector_db"
    ) -> str:
        """벡터DB JSON으로 저장"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # 벡터DB 결과 생성
        vector_db_result = VectorDBResult(
            company=chunks[0].metadata.get("company", "Unknown Company")
            if chunks
            else "Unknown Company",
            total_chunks=len(chunks),
            total_vectors=len(chunks),  # 간단한 버전
            index_name=self.config.index_name,
            creation_date=datetime.now().isoformat(),
            metadata={
                "provider": self.config.provider,
                "embedding_dim": self.config.embedding_dim,
                "similarity_metric": self.config.similarity_metric,
            },
        )

        # 청크 JSON 저장
        chunks_data = [chunk.to_dict() for chunk in chunks]

        # 벡터DB 구조 저장
        vector_db_path = output_dir / f"{vector_db_result.company}_vector_db.json"

        with open(vector_db_path, "w", encoding="utf-8") as f:
            json.dump(
                {"vector_db_result": vector_db_result.to_dict(), "chunks": chunks_data},
                f,
                ensure_ascii=False,
                indent=2,
            )

        # 벡터만 따로 저장 (검색용)
        vectors_path = output_dir / f"{vector_db_result.company}_vectors.json"
        with open(vectors_path, "w", encoding="utf-8") as f:
            vector_data = {
                "company": vector_db_result.company,
                "vectors": [
                    {
                        "chunk_id": chunk.chunk_id,
                        "embedding": chunk.embedding,
                        "metadata": chunk.metadata,
                    }
                    for chunk in chunks
                ],
            }
            json.dump(vector_data, f, ensure_ascii=False, indent=2)

        print(f"📁 Saved vector DB to {vector_db_path}")
        print(f"📁 Saved vectors to {vectors_path}")

        return str(vector_db_path)

    def upload_to_provider(self, chunks: List[VectorChunk]) -> bool:
        """벡터DB를 제공업체에 업로드"""
        # 실제 구현 시 Pinecone/Qdrant/Chroma API 연동
        # 여기서는 테스트용 로직

        print(f"🚀 Uploading {len(chunks)} vectors to {self.config.provider}...")

        if self.config.provider == "pinecone":
            # Pinecone 업로드 로직 (실제 구현 시)
            print("  - Pinecone: Uploading vectors...")
            # pinecone.Index(self.config.index_name).upsert(vectors)

        elif self.config.provider == "qdrant":
            # Qdrant 업로드 로직 (실제 구현 시)
            print("  - Qdrant: Uploading vectors...")
            # qdrant_client.upsert(vectors)

        elif self.config.provider == "chroma":
            # Chroma 업로드 로직 (실제 구현 시)
            print("  - Chroma: Uploading vectors...")
            # chroma_client.add(vectors)

        else:
            print(f"⚠️  Unsupported provider: {self.config.provider}")
            return False

        print("✅ Upload completed")
        return True

    def query_vectors(self, query: str, top_k: int = 5) -> List[Dict]:
        """벡터DB 쿼리"""
        # 실제 구현 시 제공업체 API 호출
        # 여기서는 테스트용 랜덤 결과

        print(f"🔍 Querying vectors for: {query}")

        # 테스트용 결과 생성
        results = []
        for i in range(top_k):
            results.append(
                {
                    "chunk_id": f"test_chunk_{i}",
                    "score": round(1.0 - (i * 0.1), 2),
                    "metadata": {
                        "company": "Test Company",
                        "skill": f"Skill {i}",
                        "relevance": f"High relevance",
                    },
                }
            )

        return results


def main():
    """테스트용 메인 함수"""
    # 벡터DB 설정
    config = VectorDBConfig(
        provider="pinecone",
        api_key="your_api_key",
        environment="us-east1-gcp",
        index_name="job-analyzer-vector-db",
        embedding_dim=1536,
        similarity_metric="cosine",
    )

    generator = VectorDBGenerator(config)

    # 테스트 기업 데이터
    test_company_data = {
        "company": "Test AI Company",
        "industry": "AI/Fintech",
        "real_required_skills": [
            {"skill": "Python", "level": "상", "evidence": "Core tech"},
            {"skill": "Django", "level": "상", "evidence": "Main framework"},
            {"skill": "AWS", "level": "상", "evidence": "Cloud infrastructure"},
            {"skill": "Docker", "level": "중", "evidence": "Deployment"},
            {"skill": "Machine Learning", "level": "중", "evidence": "AI projects"},
            {"skill": "PostgreSQL", "level": "중", "evidence": "Database"},
            {"skill": "React", "level": "하", "evidence": "Frontend"},
            {"skill": "Kubernetes", "level": "하", "evidence": "Orchestration"},
        ],
        "core_roles": [
            "backend developer",
            "devops engineer",
            "data engineer",
            "ml engineer",
        ],
        "architecture_focus": [
            "microservices",
            "cloud-native",
            "real-time",
            "event-driven",
        ],
        "tech_priority": ["Python", "Django", "AWS", "Docker", "PostgreSQL", "React"],
        "source_urls": [
            "https://example.com/company",
            "https://example.com/blog/tech-stack",
            "https://github.com/example/repo",
        ],
    }

    # 벡터 생성
    print("🔄 Generating vector database...")
    chunks = generator.generate_company_vectors(test_company_data)

    # JSON으로 저장
    print("📁 Saving to JSON...")
    vector_db_path = generator.save_to_json(chunks)

    # 제공업체에 업로드
    print("🚀 Uploading to provider...")
    upload_success = generator.upload_to_provider(chunks)

    # 쿼리 테스트
    print("🔍 Testing query...")
    query_results = generator.query_vectors("Python backend developer", top_k=3)

    print(f"\n📊 Vector DB Results:")
    print(f"Company: {test_company_data.get('company')}")
    print(f"Total Chunks: {len(chunks)}")
    print(f"Upload Success: {upload_success}")
    print(f"Query Results: {len(query_results)} matches")

    for i, result in enumerate(query_results, 1):
        print(f"  {i}. {result['metadata']['skill']} - Score: {result['score']}")


if __name__ == "__main__":
    main()
