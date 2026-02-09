"""
Structured Output Module

중간 산출물 생성 모듈로 각 소스별 구조화된 분석 결과를 JSON 형식으로 생성합니다.

핵심 기능:
- 기업 페이지 분석 결과 JSON 생성
- JD 요구기술 분석 결과 JSON 생성
- GitHub 레포 분석 결과 JSON 생성
- 중간 산출물 스키마 검증
"""

import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path


# 중간 산출물 스키마
@dataclass
class SolutionPageAnalysis:
    """솔루션 페이지 분석 중간 산출물"""

    company: str
    product: str
    domain: str
    core_features: List[str]
    tech_keywords: List[str]
    architecture_keywords: List[str]
    business_keywords: List[str]
    target_customer: List[str]
    inferred_stack: List[str]
    inferred_role: List[str]
    source_url: str
    crawled_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class TechBlogAnalysis:
    """기술 블로그 분석 중간 산출물"""

    company: str
    post_title: str
    tech_stack: List[str]
    problem_type: List[str]
    solution_type: List[str]
    scale: str
    difficulty: str
    inferred_engineer_role: List[str]
    source_url: str
    crawled_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ProductionPageAnalysis:
    """프로덕션/서비스 페이지 분석 중간 산출물"""

    company: str
    service_name: str
    platform_type: str
    real_time: bool
    data_scale: str
    ai_usage: str
    backend_stack: List[str]
    infra_stack: List[str]
    pipeline: List[str]
    source_url: str
    crawled_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class GitHubRepoAnalysis:
    """GitHub 레포 분석 중간 산출물"""

    company: str
    repo: str
    main_language: str
    framework: List[str]
    architecture_pattern: List[str]
    key_libraries: List[str]
    core_modules: List[str]
    orchestrator_functions: List[str]
    dependency_depth: List[str]
    code_complexity: str
    test_presence: bool
    source_url: str
    crawled_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class JDRequirementsAnalysis:
    """JD 요구기술 분석 중간 산출물"""

    company: str
    job_title: str
    required_skills: List[str]
    preferred_skills: List[str]
    required_experience: str
    required_education: str
    job_description: str
    source_url: str
    crawled_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class CompanySkillGraph:
    """기업 요구역량 그래프 중간 산출물"""

    company: str
    industry: str
    real_required_skills: List[Dict[str, str]]
    core_roles: List[str]
    architecture_focus: List[str]
    tech_priority: List[str]
    source_urls: List[str]
    analysis_date: str

    def to_dict(self) -> Dict:
        return asdict(self)


class StructuredOutputGenerator:
    """중간 산출물 JSON 생성기"""

    def __init__(self, output_dir: str = "./intermediate_outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_solution_page_analysis(self, data: Dict) -> str:
        """솔루션 페이지 분석 JSON 생성"""
        analysis = SolutionPageAnalysis(
            company=data.get("company", ""),
            product=data.get("product", ""),
            domain=data.get("domain", ""),
            core_features=data.get("core_features", []),
            tech_keywords=data.get("tech_keywords", []),
            architecture_keywords=data.get("architecture_keywords", []),
            business_keywords=data.get("business_keywords", []),
            target_customer=data.get("target_customer", []),
            inferred_stack=data.get("inferred_stack", []),
            inferred_role=data.get("inferred_role", []),
            source_url=data.get("source_url", ""),
            crawled_at=datetime.now().isoformat(),
        )

        output_path = (
            self.output_dir
            / f"{analysis.company}_solution_page_{analysis.product}.json"
        )
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def generate_tech_blog_analysis(self, data: Dict) -> str:
        """기술 블로그 분석 JSON 생성"""
        analysis = TechBlogAnalysis(
            company=data.get("company", ""),
            post_title=data.get("post_title", ""),
            tech_stack=data.get("tech_stack", []),
            problem_type=data.get("problem_type", []),
            solution_type=data.get("solution_type", []),
            scale=data.get("scale", ""),
            difficulty=data.get("difficulty", ""),
            inferred_engineer_role=data.get("inferred_engineer_role", []),
            source_url=data.get("source_url", ""),
            crawled_at=datetime.now().isoformat(),
        )

        output_path = (
            self.output_dir / f"{analysis.company}_tech_blog_{analysis.post_title}.json"
        )
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def generate_production_page_analysis(self, data: Dict) -> str:
        """프로덕션 페이지 분석 JSON 생성"""
        analysis = ProductionPageAnalysis(
            company=data.get("company", ""),
            service_name=data.get("service_name", ""),
            platform_type=data.get("platform_type", ""),
            real_time=data.get("real_time", False),
            data_scale=data.get("data_scale", ""),
            ai_usage=data.get("ai_usage", ""),
            backend_stack=data.get("backend_stack", []),
            infra_stack=data.get("infra_stack", []),
            pipeline=data.get("pipeline", []),
            source_url=data.get("source_url", ""),
            crawled_at=datetime.now().isoformat(),
        )

        output_path = (
            self.output_dir
            / f"{analysis.company}_production_{analysis.service_name}.json"
        )
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def generate_github_repo_analysis(self, data: Dict) -> str:
        """GitHub 레포 분석 JSON 생성"""
        analysis = GitHubRepoAnalysis(
            company=data.get("company", ""),
            repo=data.get("repo", ""),
            main_language=data.get("main_language", ""),
            framework=data.get("framework", []),
            architecture_pattern=data.get("architecture_pattern", []),
            key_libraries=data.get("key_libraries", []),
            core_modules=data.get("core_modules", []),
            orchestrator_functions=data.get("orchestrator_functions", []),
            dependency_depth=data.get("dependency_depth", []),
            code_complexity=data.get("code_complexity", ""),
            test_presence=data.get("test_presence", False),
            source_url=data.get("source_url", ""),
            crawled_at=datetime.now().isoformat(),
        )

        output_path = (
            self.output_dir / f"{analysis.company}_github_{analysis.repo}.json"
        )
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def generate_jd_requirements_analysis(self, data: Dict) -> str:
        """JD 요구기술 분석 JSON 생성"""
        analysis = JDRequirementsAnalysis(
            company=data.get("company", ""),
            job_title=data.get("job_title", ""),
            required_skills=data.get("required_skills", []),
            preferred_skills=data.get("preferred_skills", []),
            required_experience=data.get("required_experience", ""),
            required_education=data.get("required_education", ""),
            job_description=data.get("job_description", ""),
            source_url=data.get("source_url", ""),
            crawled_at=datetime.now().isoformat(),
        )

        output_path = (
            self.output_dir / f"{analysis.company}_jd_{analysis.job_title}.json"
        )
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def generate_company_skill_graph(self, data: Dict) -> str:
        """기업 요구역량 그래프 JSON 생성"""
        analysis = CompanySkillGraph(
            company=data.get("company", ""),
            industry=data.get("industry", ""),
            real_required_skills=data.get("real_required_skills", []),
            core_roles=data.get("core_roles", []),
            architecture_focus=data.get("architecture_focus", []),
            tech_priority=data.get("tech_priority", []),
            source_urls=data.get("source_urls", []),
            analysis_date=datetime.now().isoformat(),
        )

        output_path = self.output_dir / f"{analysis.company}_skill_graph.json"
        self._save_json(analysis.to_dict(), output_path)
        return str(output_path)

    def _save_json(self, data: Dict, filepath: Path):
        """JSON 파일 저장"""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"📄 Saved to {filepath}")

    def validate_schema(self, data: Dict, schema_type: str) -> bool:
        """JSON 스키마 검증"""
        required_fields = {
            "solution_page": ["company", "product", "domain", "core_features"],
            "tech_blog": ["company", "post_title", "tech_stack", "problem_type"],
            "production_page": ["company", "service_name", "platform_type"],
            "github_repo": ["company", "repo", "main_language"],
            "jd_requirements": ["company", "job_title", "required_skills"],
            "company_skill_graph": ["company", "industry", "real_required_skills"],
        }

        fields = required_fields.get(schema_type, [])
        for field in fields:
            if field not in data:
                print(f"❌ Missing required field: {field}")
                return False

        print(f"✅ Schema validation passed for {schema_type}")
        return True


class IntermediateOutputManager:
    """중간 산출물 관리자"""

    def __init__(self, output_dir: str = "./intermediate_outputs"):
        self.output_dir = Path(output_dir)
        self.generator = StructuredOutputGenerator(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_all_intermediate_outputs(self, analyses: Dict):
        """모든 중간 산출물 저장"""
        output_files = []

        # 솔루션 페이지 분석
        if "solution_page" in analyses:
            file_path = self.generator.generate_solution_page_analysis(
                analyses["solution_page"]
            )
            output_files.append((file_path, "solution_page"))

        # 기술 블로그 분석
        if "tech_blog" in analyses:
            file_path = self.generator.generate_tech_blog_analysis(
                analyses["tech_blog"]
            )
            output_files.append((file_path, "tech_blog"))

        # 프로덕션 페이지 분석
        if "production_page" in analyses:
            file_path = self.generator.generate_production_page_analysis(
                analyses["production_page"]
            )
            output_files.append((file_path, "production_page"))

        # GitHub 레포 분석
        if "github_repo" in analyses:
            file_path = self.generator.generate_github_repo_analysis(
                analyses["github_repo"]
            )
            output_files.append((file_path, "github_repo"))

        # JD 요구기술 분석
        if "jd_requirements" in analyses:
            file_path = self.generator.generate_jd_requirements_analysis(
                analyses["jd_requirements"]
            )
            output_files.append((file_path, "jd_requirements"))

        # 기업 요구역량 그래프
        if "company_skill_graph" in analyses:
            file_path = self.generator.generate_company_skill_graph(
                analyses["company_skill_graph"]
            )
            output_files.append((file_path, "company_skill_graph"))

        return output_files

    def load_intermediate_output(self, filepath: str) -> Dict:
        """중간 산출물 로드"""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data

    def list_intermediate_outputs(self) -> List[Dict]:
        """중간 산출물 목록 조회"""
        outputs = []
        for filepath in self.output_dir.glob("**/*.json"):
            outputs.append(
                {
                    "filename": filepath.name,
                    "filepath": str(filepath),
                    "size": filepath.stat().st_size,
                    "modified": datetime.fromtimestamp(
                        filepath.stat().st_mtime
                    ).isoformat(),
                }
            )
        return outputs


def main():
    """테스트용 메인 함수"""
    manager = IntermediateOutputManager()

    # 테스트 데이터 (실제 데이터로 변경 필요)
    test_data = {
        "solution_page": {
            "company": "Test Company",
            "product": "Test Product",
            "domain": "ai/fintech",
            "core_features": ["feature1", "feature2"],
            "tech_keywords": ["Python", "Django"],
            "architecture_keywords": ["microservices", "cloud-native"],
            "business_keywords": ["finance", "banking"],
            "target_customer": ["enterprise"],
            "inferred_stack": ["Python", "AWS"],
            "inferred_role": ["backend developer"],
            "source_url": "https://example.com",
        }
    }

    # 중간 산출물 저장
    output_files = manager.save_all_intermediate_outputs(test_data)
    print(f"\n📁 Saved files:")
    for filepath, output_type in output_files:
        print(f"  - {filepath} ({output_type})")

    # 파일 목록 조회
    print(f"\n📋 Intermediate outputs:")
    outputs = manager.list_intermediate_outputs()
    for output in outputs:
        print(f"  - {output['filename']} ({output['size']} bytes)")


if __name__ == "__main__":
    main()
