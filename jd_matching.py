"""
JD Matching Analysis Module

JD 매칭 분석 모듈로 JD와 기업 요구역량, 코드 분석을 비교하여 매칭 결과를 생성합니다.

핵심 기능:
- JD vs 실제기업역량 비교 분석
- JD vs 코드 분석 비교
- Gap 분석 및 추천사항 생성
- 최종 매칭 결과 JSON 생성
"""

import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

# JD 매칭 분석 결과 스키마
@dataclass
class JDMatchAnalysisResult:
    """JD 매칭 분석 최종 결과"""
    company: str
    job_title: str
    jd_requirements: List[Dict[str, str]]
    company_requirements: List[Dict[str, str]]
    code_requirements: List[Dict[str, str]]
    missing_from_jd: List[str]
    over_specified: List[str]
    real_focus: List[str]
    jd_accuracy_score: str
    overall_match_score: float
    recommendations: List[str]
    analysis_date: str
    
    def to_dict(self) -> Dict:
        return asdict(self)

class JDMatchingAnalyzer:
    """JD 매칭 분석 엔진"""
    
    def __init__(self):
        # 기술 중요도 가중치
        self.tech_weight = {
            'backend': 0.25,
            'frontend': 0.15,
            'devops': 0.20,
            'data': 0.15,
            'ai_ml': 0.15,
            'infrastructure': 0.10
        }
        
        # 경험 가중치
        self.experience_weight = {
            'junior': 0.3,
            'mid-level': 0.5,
            'senior': 0.8,
            'staff': 1.0
        }
        
        # 교육 가중치
        self.education_weight = {
            'bachelor': 0.7,
            'master': 0.9,
            'phd': 1.0,
            'no degree': 0.3
        }
    
    def _extract_skills_from_requirements(self, requirements: List[Dict[str, str]]) -> List[str]:
        """요구사항에서 기술 스택 추출"""
        skills = []
        for req in requirements:
            if 'skill' in req:
                skills.append(req['skill'].lower())
        return skills
    
    def _calculate_match_score(self, jd_skills: List[str], company_skills: List[str]) -> float:
        """기술 스택 매칭 점수 계산"""
        if not jd_skills and not company_skills:
            return 1.0
        
        jd_set = set(jd_skills)
        company_set = set(company_skills)
        
        # 교집합 (일치하는 기술)
        matching_skills = jd_set & company_set
        match_ratio = len(matching_skills) / max(len(jd_set), 1)
        
        # 역량 수준 고려 (간단한 버전)
        level_factor = 1.0
        if len(matching_skills) < len(jd_set) * 0.5:
            level_factor = 0.7
        elif len(matching_skills) < len(jd_set) * 0.8:
            level_factor = 0.9
        
        return round(match_ratio * level_factor, 2)
    
    def _calculate_overall_score(self, jd_result: Dict, company_result: Dict, code_result: Dict) -> float:
        """종합 매칭 점수 계산"""
        # 기술 스택 매칭 점수
        jd_skills = self._extract_skills_from_requirements(jd_result.get('required_skills', []))
        company_skills = self._extract_skills_from_requirements(company_result.get('real_required_skills', []))
        
        tech_match_score = self._calculate_match_score(jd_skills, company_skills)
        
        # 경험 매칭 점수
        experience_score = 0.5  # 간단한 버전 - 실제 구현 시 더 복잡한 로직 필요
        
        # 교육 매칭 점수
        education_score = 0.5  # 간단한 버전 - 실제 구현 시 더 복잡한 로직 필요
        
        # 종합 점수 (가중 평균)
        overall_score = (tech_match_score * 0.6 + 
                        experience_score * 0.2 + 
                        education_score * 0.2)
        
        return round(overall_score, 2)
    
    def _generate_recommendations(self, missing_skills: List[str], over_skills: List[str], real_focus: List[str]) -> List[str]:
        """추천사항 생성"""
        recommendations = []
        
        if missing_skills:
            recommendations.append(f"JD에 {len(missing_skills)}개의 실제 요구 기술이 누락됨: {', '.join(missing_skills[:3])}...")
            recommendations.append("JD를 실제 기업 요구사항에 맞게 업데이트 고려")
        
        if over_skills:
            recommendations.append(f"JD에 {len(over_skills)}개의 과도한 기술 요구사항 있음: {', '.join(over_skills[:3])}...")
            recommendations.append("기술 요구사항을 간소화하여 지원자 범위 확대 고려")
        
        if real_focus:
            recommendations.append(f"실제 핵심 기술 초점: {', '.join(real_focus)}")
            recommendations.append("핵심 기술에 집중하여 채용 효율성 높이기")
        
        if not missing_skills and not over_skills:
            recommendations.append("JD가 실제 기업 요구사항과 매우 잘 일치함")
            recommendations.append("현재 JD를 유지하는 것을 권장")
        
        return recommendations
    
    def analyze_jd_match(self, 
                         company: str,
                         job_title: str,
                         jd_result: Dict,
                         company_result: Dict,
                         code_result: Dict) -> JDMatchAnalysisResult:
        """JD 매칭 분석"""
        # 기술 스택 비교
        jd_skills = self._extract_skills_from_requirements(jd_result.get('required_skills', []))
        company_skills = self._extract_skills_from_requirements(company_result.get('real_required_skills', []))
        
        jd_set = set(jd_skills)
        company_set = set(company_skills)
        
        missing_from_jd = list(company_set - jd_set)
        over_specified = list(jd_set - company_set)
        real_focus = [skill["skill"] for skill in company_result.get('real_required_skills', []) if skill.get("level") == "상"]
        
        # JD 정확도 점수
        total_jd_skills = len(jd_set)
        matching_skills = len(jd_set & company_set)
        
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
        
        # 종합 매칭 점수
        overall_match_score = self._calculate_overall_score(jd_result, company_result, code_result)
        
        # 추천사항
        recommendations = self._generate_recommendations(missing_from_jd, over_specified, real_focus)
        
        result = JDMatchAnalysisResult(
            company=company,
            job_title=job_title,
            jd_requirements=jd_result.get('required_skills', []),
            company_requirements=company_result.get('real_required_skills', []),
            code_requirements=code_result.get('core_modules', []),
            missing_from_jd=missing_from_jd,
            over_specified=over_specified,
            real_focus=real_focus,
            jd_accuracy_score=jd_accuracy_score,
            overall_match_score=overall_match_score,
            recommendations=recommendations,
            analysis_date=datetime.now().isoformat()
        )
        
        return result
    
    def save_analysis_result(self, result: JDMatchAnalysisResult, output_dir: str = "./intermediate_outputs") -> str:
        """분석 결과 JSON으로 저장"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"{result.company}_jd_match_{result.job_title.replace(' ', '_')}.json"
        output_path = output_dir / filename
        
        result_data = asdict(result)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
        print(f"📄 Saved JD match analysis to {output_path}")
        return str(output_path)
    
    def generate_match_report(self, result: JDMatchAnalysisResult) -> str:
        """매칭 리포트 생성"""
        report = f"""
JD Matching Analysis Report
{'='*50}

Company: {result.company}
Job Title: {result.job_title}
Analysis Date: {result.analysis_date}

{'='*50}
JD Accuracy Score: {result.jd_accuracy_score}
Overall Match Score: {result.overall_match_score}/1.0
{'='*50}

📊 Match Analysis Summary
{'-'*50}

Missing from JD ({len(result.missing_from_jd)}):
{'', '.join(result.missing_from_jd[:5])}{\n... if len(result.missing_from_jd) > 5 else ""}

Over Specified ({len(result.over_specified)}):
{'', '.join(result.over_specified[:5])}{\n... if len(result.over_specified) > 5 else ""}

Real Focus:
{'', '.join(result.real_focus)}

{'='*50}
Recommendations
{'='*50}

"""
        
        for i, rec in enumerate(result.recommendations, 1):
            report += f"{i}. {rec}\n"
        
        report += f"\n{'='*50}
Analysis Details
{'='*50}
\n"
        
        report += f"JD Requirements ({len(result.jd_requirements)}):\n"
        for req in result.jd_requirements[:5]:  # 상위 5개만
            report += f"  - {req.get('skill', 'N/A')} ({req.get('level', 'N/A')})\n"
        
        report += f"\nCompany Requirements ({len(result.company_requirements)}):\n"
        for req in result.company_requirements[:5]:  # 상위 5개만
            report += f"  - {req.get('skill', 'N/A')} ({req.get('level', 'N/A')})\n"
        
        return report

def main():
    """테스트용 메인 함수"""
    analyzer = JDMatchingAnalyzer()
    
    # 테스트 데이터 (실제 데이터로 변경 필요)
    test_company = "Test Company"
    test_job_title = "Senior Python Developer"
    
    test_jd_result = {
        "company": test_company,
        "job_title": test_job_title,
        "required_skills": [
            {"skill": "Python", "level": "상"},
            {"skill": "Django", "level": "중"},
            {"skill": "REST API", "level": "중"},
            {"skill": "AWS", "level": "중"}
        ],
        "preferred_skills": [
            {"skill": "Docker", "level": "하"},
            {"skill": "Kubernetes", "level": "하"}
        ],
        "required_experience": "5+ years",
        "required_education": "Bachelor's degree",
        "job_description": "Senior Python developer with experience in web development and cloud technologies."
    }
    
    test_company_result = {
        "company": test_company,
        "industry": "AI/Fintech",
        "real_required_skills": [
            {"skill": "Python", "level": "상", "evidence": "Core tech"},
            {"skill": "Django", "level": "상", "evidence": "Main framework"},
            {"skill": "AWS", "level": "상", "evidence": "Cloud infrastructure"},
            {"skill": "Docker", "level": "중", "evidence": "Deployment"},
            {"skill": "Machine Learning", "level": "중", "evidence": "AI projects"},
            {"skill": "PostgreSQL", "level": "중", "evidence": "Database"}
        ],
        "core_roles": ["backend developer", "devops engineer", "data engineer"],
        "architecture_focus": ["microservices", "cloud-native", "real-time"],
        "tech_priority": ["Python", "Django", "AWS", "Docker", "PostgreSQL"]
    }
    
    test_code_result = {
        "company": test_company,
        "repo": "example-repo",
        "core_modules": ["payment_service", "user_auth", "data_pipeline", "api_gateway", "monitoring"],
        "source_url": "https://github.com/example/example-repo"
    }
    
    # JD 매칭 분석
    print("🔍 Analyzing JD match...")
    result = analyzer.analyze_jd_match(
        company=test_company,
        job_title=test_job_title,
        jd_result=test_jd_result,
        company_result=test_company_result,
        code_result=test_code_result
    )
    
    # 결과 출력
    print(f"\n📊 Analysis Results:")
    print(f"Company: {result.company}")
    print(f"Job Title: {result.job_title}")
    print(f"JD Accuracy Score: {result.jd_accuracy_score}")
    print(f"Overall Match Score: {result.overall_match_score}/1.0")
    print(f"Missing from JD: {len(result.missing_from_jd)} skills")
    print(f"Over Specified: {len(result.over_specified)} skills")
    print(f"Real Focus: {len(result.real_focus)} skills")
    print(f"Recommendations: {len(result.recommendations)} items")
    
    # 리포트 생성
    report = analyzer.generate_match_report(result)
    print(f"\n📋 Match Report:\n{report}")
    
    # 결과 저장
    analyzer.save_analysis_result(result)

if __name__ == "__main__":
    main()