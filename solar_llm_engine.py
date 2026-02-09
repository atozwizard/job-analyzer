"""
Solar LLM Inference Engine

Solar LLM 추론 레이어 모듈로 4종류 LLM 추론 기능을 구현합니다.

핵심 기능:
- page analyzer: 각 페이지 → 역량 추출
- company competency builder: 모든 페이지 종합 → 기업 요구역량 정의
- JD analyzer: JD → 요구역량 구조화
- gap analyzer: JD vs 실제기업역량 vs 코드 비교
"""

import json
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime


# 추론 결과 스키마
@dataclass
class PageAnalysisResult:
    """페이지 분석 추론 결과"""

    company: str
    source: str
    page_title: str
    extracted_skills: List[str]
    skill_categories: List[str]
    confidence_score: float
    evidence: str
    analysis_date: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class CompanyCompetencyResult:
    """기업 요구역량 추론 결과"""

    company: str
    industry: str
    real_required_skills: List[Dict[str, str]]
    core_roles: List[str]
    architecture_focus: List[str]
    tech_priority: List[str]
    source_urls: List[str]
    confidence_score: float
    analysis_date: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class JDRequirementsResult:
    """JD 요구기술 추론 결과"""

    company: str
    job_title: str
    required_skills: List[str]
    preferred_skills: List[str]
    required_experience: str
    required_education: str
    job_description: str
    skill_categories: List[str]
    confidence_score: float
    analysis_date: str

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class GapAnalysisResult:
    """Gap 분석 추론 결과"""

    company: str
    job_title: str
    missing_from_jd: List[str]
    over_specified: List[str]
    real_focus: List[str]
    jd_accuracy_score: str
    recommendations: List[str]
    analysis_date: str

    def to_dict(self) -> Dict:
        return asdict(self)


class SolarLLMInferenceEngine:
    """Solar LLM 추론 엔진"""

    def __init__(self, upstage_api_key: str):
        self.upstage_api_key = upstage_api_key
        # 기술 스택 분류 기준
        self.tech_categories = {
            "backend": [
                "python",
                "java",
                "javascript",
                "nodejs",
                "django",
                "flask",
                "spring",
                "fastapi",
                "rest api",
                "graphql",
            ],
            "frontend": [
                "react",
                "vue",
                "angular",
                "typescript",
                "html",
                "css",
                "javascript",
                "webpack",
                "babel",
            ],
            "mobile": ["ios", "android", "swift", "kotlin", "react native", "flutter"],
            "devops": [
                "docker",
                "kubernetes",
                "jenkins",
                "gitlab ci",
                "aws",
                "gcp",
                "azure",
                "terraform",
                "ansible",
            ],
            "data": [
                "sql",
                "nosql",
                "mongodb",
                "postgresql",
                "mysql",
                "redis",
                "elasticsearch",
                "pandas",
                "numpy",
                "spark",
            ],
            "ai_ml": [
                "machine learning",
                "deep learning",
                "tensorflow",
                "pytorch",
                "scikit-learn",
                "nlp",
                "computer vision",
                "llm",
                "langchain",
            ],
            "infrastructure": [
                "linux",
                "networking",
                "security",
                "system administration",
                "monitoring",
                "logging",
            ],
            "collaboration": [
                "git",
                "github",
                "agile",
                "scrum",
                "code review",
                "technical writing",
            ],
        }

        # 역할 분류 기준
        self.role_categories = [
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
            "ios developer",
            "android developer",
            "embedded engineer",
            "game developer",
        ]

    def _categorize_skills(self, skills: List[str]) -> List[str]:
        """기술 스택을 카테고리로 분류"""
        categories = set()

        for skill in skills:
            skill_lower = skill.lower()
            for category, keywords in self.tech_categories.items():
                if any(keyword in skill_lower for keyword in keywords):
                    categories.add(category)

        return list(categories)

    def _calculate_confidence_score(
        self, evidence_length: int, match_count: int
    ) -> float:
        """신뢰도 점수 계산"""
        if evidence_length == 0:
            return 0.0

        base_score = min(match_count / 10, 1.0)  # 최대 10개 매칭까지
        length_factor = min(evidence_length / 1000, 1.0)  # 최대 1000자

        return round((base_score * 0.7 + length_factor * 0.3), 2)

    def page_analyzer(
        self, company: str, source: str, page_content: str, source_url: str
    ) -> PageAnalysisResult:
        """페이지 분석 추론"""
        # 실제 LLM 추론 대신 테스트용 로직 (실제 구현 시 Solar LLM 연동)
        # 실제 구현 시 이 부분을 Solar LLM API 호출로 대체

        # 기술 스택 추출 (간단한 버전)
        tech_keywords = [
            "python",
            "java",
            "javascript",
            "react",
            "vue",
            "nodejs",
            "django",
            "flask",
            "spring",
            "aws",
            "gcp",
            "docker",
            "kubernetes",
            "sql",
            "nosql",
            "mongodb",
            "postgresql",
            "mysql",
            "redis",
            "kafka",
            "tensorflow",
            "pytorch",
            "machine learning",
            "ai",
            "data science",
        ]

        extracted_skills = []
        for keyword in tech_keywords:
            if keyword in page_content.lower():
                extracted_skills.append(keyword)

        # 카테고리 분류
        skill_categories = self._categorize_skills(extracted_skills)

        # 신뢰도 점수 계산
        confidence_score = self._calculate_confidence_score(
            len(page_content), len(extracted_skills)
        )

        # 추론 결과 생성
        result = PageAnalysisResult(
            company=company,
            source=source,
            page_title=f"{source} Analysis",
            extracted_skills=extracted_skills,
            skill_categories=skill_categories,
            confidence_score=confidence_score,
            evidence=page_content[:200] + "..."
            if len(page_content) > 200
            else page_content,
            analysis_date=datetime.now().isoformat(),
        )

        return result

    def company_competency_builder(
        self, company: str, industry: str, page_results: List[PageAnalysisResult]
    ) -> CompanyCompetencyResult:
        """기업 요구역량 추론"""
        # 모든 페이지 결과 종합
        all_skills = []
        all_sources = []

        for page_result in page_results:
            all_skills.extend(page_result.extracted_skills)
            all_sources.append(page_result.source)

        # 기술 중요도 계산 (간단한 버전)
        skill_counter = Counter(all_skills)
        sorted_skills = skill_counter.most_common()

        # 실제 요구 역량 정의
        real_required_skills = []
        for skill, count in sorted_skills[:10]:  # 상위 10개 기술
            level = "상" if count > 3 else "중" if count > 1 else "하"
            real_required_skills.append(
                {
                    "skill": skill,
                    "level": level,
                    "evidence": f"Detected in {count} sources",
                }
            )

        # 핵심 역할 추론
        core_roles = []
        for role in self.role_categories:
            if role in ",".join(all_skills).lower():
                core_roles.append(role)

        # 아키텍처 초점 추론
        architecture_focus = []
        if any("microservices" in skill.lower() for skill in all_skills):
            architecture_focus.append("microservices")
        if any("cloud" in skill.lower() for skill in all_skills):
            architecture_focus.append("cloud-native")
        if any("realtime" in skill.lower() for skill in all_skills):
            architecture_focus.append("real-time systems")

        # 기술 중요도 추론
        tech_priority = [skill for skill, _ in sorted_skills[:5]]  # 상위 5개 기술

        # 신뢰도 점수 계산
        confidence_score = self._calculate_confidence_score(
            len(page_results), len(real_required_skills)
        )

        result = CompanyCompetencyResult(
            company=company,
            industry=industry,
            real_required_skills=real_required_skills,
            core_roles=core_roles[:5],  # 최대 5개
            architecture_focus=architecture_focus,
            tech_priority=tech_priority,
            source_urls=all_sources,
            confidence_score=confidence_score,
            analysis_date=datetime.now().isoformat(),
        )

        return result

    def jd_analyzer(
        self, company: str, job_title: str, job_description: str, source_url: str
    ) -> JDRequirementsResult:
        """JD 요구기술 추론"""
        # JD 텍스트에서 기술 스택 추출 (간단한 버전)
        jd_keywords = [
            "python",
            "java",
            "javascript",
            "react",
            "vue",
            "nodejs",
            "django",
            "flask",
            "spring",
            "aws",
            "gcp",
            "docker",
            "kubernetes",
            "sql",
            "nosql",
            "mongodb",
            "postgresql",
            "mysql",
            "redis",
            "kafka",
            "tensorflow",
            "pytorch",
            "machine learning",
            "ai",
            "data science",
            "rest api",
            "graphql",
            "microservices",
            "cloud",
            "realtime",
        ]

        required_skills = []
        preferred_skills = []

        for keyword in jd_keywords:
            if keyword in job_description.lower():
                if (
                    f"preferred" in job_description.lower()
                    or f"nice to have" in job_description.lower()
                ):
                    preferred_skills.append(keyword)
                else:
                    required_skills.append(keyword)

        # 경험 및 학력 추출 (간단한 버전)
        required_experience = ""
        required_education = ""

        if "senior" in job_description.lower() or "5+ years" in job_description.lower():
            required_experience = "5+ years"
        elif (
            "junior" in job_description.lower()
            or "1-3 years" in job_description.lower()
        ):
            required_experience = "1-3 years"

        if "bachelor" in job_description.lower() or "b.s." in job_description.lower():
            required_education = "Bachelor's degree"
        elif "master" in job_description.lower() or "m.s." in job_description.lower():
            required_education = "Master's degree"

        # 카테고리 분류
        skill_categories = self._categorize_skills(required_skills + preferred_skills)

        # 신뢰도 점수 계산
        confidence_score = self._calculate_confidence_score(
            len(job_description), len(required_skills)
        )

        result = JDRequirementsResult(
            company=company,
            job_title=job_title,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            required_experience=required_experience,
            required_education=required_education,
            job_description=job_description[:200] + "..."
            if len(job_description) > 200
            else job_description,
            skill_categories=skill_categories,
            confidence_score=confidence_score,
            analysis_date=datetime.now().isoformat(),
        )

        return result

    def gap_analyzer(
        self,
        company: str,
        job_title: str,
        jd_result: JDRequirementsResult,
        company_skill_result: CompanyCompetencyResult,
    ) -> GapAnalysisResult:
        """Gap 분석 추론"""
        # JD에 없는 실제 요구 기술
        jd_skill_set = set(jd_result.required_skills + jd_result.preferred_skills)
        company_skill_set = set(
            [skill["skill"] for skill in company_skill_result.real_required_skills]
        )

        missing_from_jd = list(company_skill_set - jd_skill_set)
        over_specified = list(jd_skill_set - company_skill_set)
        real_focus = [
            skill["skill"]
            for skill in company_skill_result.real_required_skills
            if skill["level"] == "상"
        ]

        # JD 정확도 점수 계산
        total_jd_skills = len(jd_skill_set)
        matching_skills = len(jd_skill_set & company_skill_set)

        if total_jd_skills == 0:
            jd_accuracy_score = "N/A"
        else:
            accuracy = matching_skills / total_jd_skills
            if accuracy > 0.8:
                jd_accuracy_score = "High"
            elif accuracy > 0.5:
                jd_accuracy_score = "Medium"
            else:
                jd_accuracy_score = "Low"

        # 추천사항 생성
        recommendations = []
        if missing_from_jd:
            recommendations.append(
                f"JD에 {len(missing_from_jd)}개의 실제 요구 기술이 누락됨"
            )
        if over_specified:
            recommendations.append(
                f"JD에 {len(over_specified)}개의 과도한 기술 요구사항 있음"
            )
        if real_focus:
            recommendations.append(f"실제 핵심 기술: {', '.join(real_focus)}")

        result = GapAnalysisResult(
            company=company,
            job_title=job_title,
            missing_from_jd=missing_from_jd,
            over_specified=over_specified,
            real_focus=real_focus,
            jd_accuracy_score=jd_accuracy_score,
            recommendations=recommendations,
            analysis_date=datetime.now().isoformat(),
        )

        return result

    def save_analysis_result(
        self,
        result: object,
        result_type: str,
        output_dir: str = "./intermediate_outputs",
    ) -> str:
        """분석 결과 JSON으로 저장"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if isinstance(result, PageAnalysisResult):
            filename = f"{result.company}_{result.source}_analysis.json"
        elif isinstance(result, CompanyCompetencyResult):
            filename = f"{result.company}_competency_analysis.json"
        elif isinstance(result, JDRequirementsResult):
            filename = f"{result.company}_jd_analysis.json"
        elif isinstance(result, GapAnalysisResult):
            filename = f"{result.company}_gap_analysis.json"
        else:
            filename = f"{result.company}_analysis.json"

        output_path = output_dir / filename

        result_data = asdict(result)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)

        print(f"📄 Saved {result_type} analysis to {output_path}")
        return str(output_path)


def main():
    """테스트용 메인 함수"""
    engine = SolarLLMInferenceEngine(upstage_api_key="your_api_key")

    # 테스트 데이터
    test_company = "Test Company"
    test_industry = "AI/Fintech"
    test_page_content = """
    This is a test company that specializes in AI and fintech solutions.
    We use Python, Django, and React for our web applications.
    Our tech stack includes AWS, Docker, and Kubernetes for deployment.
    We focus on machine learning and data science projects.
    """
    test_jd_content = """
    Senior Python Developer
    We are looking for an experienced Python developer with 5+ years of experience.
    Required skills: Python, Django, REST API, AWS
    Preferred skills: Docker, Kubernetes, Machine Learning
    Bachelor's degree in Computer Science required.
    """

    # Page Analyzer 테스트
    print("🔍 Testing Page Analyzer...")
    page_result = engine.page_analyzer(
        company=test_company,
        source="tech_blog",
        page_content=test_page_content,
        source_url="https://example.com/blog",
    )
    print(f"  - Extracted Skills: {', '.join(page_result.extracted_skills)}")
    print(f"  - Skill Categories: {', '.join(page_result.skill_categories)}")
    print(f"  - Confidence Score: {page_result.confidence_score}")

    # Company Competency Builder 테스트
    print("\n🔎 Testing Company Competency Builder...")
    company_result = engine.company_competency_builder(
        company=test_company, industry=test_industry, page_results=[page_result]
    )
    print(f"  - Real Required Skills: {len(company_result.real_required_skills)}")
    print(f"  - Core Roles: {', '.join(company_result.core_roles)}")
    print(f"  - Tech Priority: {', '.join(company_result.tech_priority)}")

    # JD Analyzer 테스트
    print("\n📋 Testing JD Analyzer...")
    jd_result = engine.jd_analyzer(
        company=test_company,
        job_title="Senior Python Developer",
        job_description=test_jd_content,
        source_url="https://example.com/jobs/1",
    )
    print(f"  - Required Skills: {', '.join(jd_result.required_skills)}")
    print(f"  - Preferred Skills: {', '.join(jd_result.preferred_skills)}")
    print(f"  - Confidence Score: {jd_result.confidence_score}")

    # Gap Analyzer 테스트
    print("\n🔍 Testing Gap Analyzer...")
    gap_result = engine.gap_analyzer(
        company=test_company,
        job_title="Senior Python Developer",
        jd_result=jd_result,
        company_skill_result=company_result,
    )
    print(f"  - Missing from JD: {len(gap_result.missing_from_jd)}")
    print(f"  - Over Specified: {len(gap_result.over_specified)}")
    print(f"  - JD Accuracy: {gap_result.jd_accuracy_score}")
    print(f"  - Recommendations: {'; '.join(gap_result.recommendations)}")

    # 결과 저장
    engine.save_analysis_result(page_result, "Page Analysis")
    engine.save_analysis_result(company_result, "Company Competency")
    engine.save_analysis_result(jd_result, "JD Requirements")
    engine.save_analysis_result(gap_result, "Gap Analysis")


if __name__ == "__main__":
    main()
