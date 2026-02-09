# Feature Development Spec
## 기업 실제 요구역량 추론 기반 JD 매칭 시스템 (Solar LLM 기반)

---

# 1. 프로젝트 목적

## 1.1 목표
기업의 공식 웹사이트, 기술블로그, GitHub 레포, 채용 JD를 기반으로

> 기업의 **실제 요구 기술역량**을 추론하고
> JD와 실제 역량의 정합성을 분석하며
> 최종적으로 **벡터DB 형태의 기업 요구역량 데이터셋**을 생성한다.

이 시스템은 단순 크롤링/요약이 아니라

- 기업 기술스택 추론
- 실제 요구역량 정의
- JD 과장/누락 분석
- 개발자 매칭용 벡터DB 생성

을 목적으로 한다.

---

# 2. 핵심 산출물 정의

## 2.1 중간 산출물
각 데이터 소스별 구조화된 분석 결과

| 소스 | 산출물 |
|------|-------|
| 솔루션 페이지 | 제품/기술 구조 분석 json |
| 기술블로그 | 기술 스택/난이도/문제해결 json |
| 프로덕션 페이지 | 실제 운영 기술 json |
| GitHub 레포 | 코드 구조/의존성/핵심모듈 json |
| JD | 요구역량 json |

## 2.2 최종 산출물

### 기업 요구역량 벡터DB json

```
{
  "company": "",
  "industry": "",
  "real_required_skills": [],
  "architecture_vector": [],
  "role_vector": [],
  "tech_stack_vector": [],
  "hiring_signal_vector": []
}
```

저장 형태:
- JSON
- Vector DB (Pinecone/Qdrant/Chroma)

---

# 3. 전체 시스템 아키텍처

```
[웹 크롤링 레이어]
  ↓
[정제/구조화 레이어]
  ↓
[중간 산출물 생성]
  ↓
[Solar LLM 추론 레이어]
  ↓
[기업 요구역량 생성]
  ↓
[JD 매칭 분석]
  ↓
[벡터DB 생성]
```

---

# 4. 데이터 수집 레이어

## 4.1 크롤링 대상

### 기업 공식 사이트
- 솔루션 페이지
- 프로덕트 페이지
- 기술 블로그
- 아키텍처 설명
- 고객 사례

### GitHub
- organization repo
- 주요 production repo
- 공모전/기술 데모 repo

### 채용공고
- JD
- 요구 기술
- 우대사항

---

# 5. 중간 산출물 스키마 정의

## 5.1 솔루션 페이지 분석

```
{
  "company": "",
  "product": "",
  "domain": "",
  "core_features": [],
  "tech_keywords": [],
  "architecture_keywords": [],
  "business_keywords": [],
  "target_customer": [],
  "inferred_stack": [],
  "inferred_role": []
}
```

목적:
- 기업 제품 기반 기술스택 추론
- 서비스 구조 파악

---

## 5.2 기술블로그 분석

기업 실제 기술력 핵심 소스

```
{
  "post_title": "",
  "tech_stack": [],
  "problem_type": [],
  "solution_type": [],
  "scale": "",
  "difficulty": "low/mid/high",
  "ml_pipeline": [],
  "infra": [],
  "inferred_engineer_role": []
}
```

목적:
- 실제 사용 기술
- 성능개선 사례
- 아키텍처 수준

---

## 5.3 프로덕션/서비스 페이지

```
{
  "service_name": "",
  "platform_type": "",
  "real_time": true,
  "data_scale": "",
  "ai_usage": "",
  "backend_stack": [],
  "infra_stack": [],
  "pipeline": []
}
```

목적:
- 실제 운영 기술
- 인프라
- 데이터 규모

---

## 5.4 GitHub 레포 분석 (핵심)

### 분석 항목
- import 기반 기술 중요도
- dependency depth
- orchestrator function
- 비즈니스 로직 집중도
- 코드 구조

```
{
  "repo": "",
  "main_language": "",
  "framework": [],
  "architecture_pattern": [],
  "key_libraries": [],

  "core_modules": [],
  "orchestrator_functions": [],
  "dependency_depth": [],
  "code_complexity": "",
  "test_presence": true,
  "coding_style": ""
}
```

목적:
- 실제 개발 역량 수준 파악
- 기술 중요도 판단

---

# 6. Solar LLM 추론 레이어

Solar는 요약용이 아니라

> 기업 요구역량 추론 엔진

으로 사용한다.

---

## 6.1 요구역량 추론

입력:
- 솔루션 중간산출물
- 블로그 중간산출물
- 레포 중간산출물

출력:

```
{
 "company": "",
 "real_required_skills": [
   {"skill":"", "level":"상/중/하", "evidence":""}
 ],
 "core_roles": [],
 "architecture_focus": [],
 "tech_priority": []
}
```

---

## 6.2 JD vs 실제역량 비교

입력:
- JD 요구기술
- 실제 요구역량

출력:

```
{
 "missing_from_jd": [],
 "over_specified": [],
 "real_focus": [],
 "jd_accuracy_score": ""
}
```

---

# 7. 벡터DB 생성

## 7.1 벡터 구조

```
{
 "company": "",
 "industry": "",
 "tech_vector": [],
 "role_vector": [],
 "architecture_vector": [],
 "difficulty_vector": [],
 "hiring_signal_vector": []
}
```

## 7.2 저장
- JSON
- Pinecone/Qdrant/Chroma

---

# 8. 팀 개발 구조

## 8.1 역할 분배

### Crawling/수집
- playwright
- sitemap crawler
- github api

### Repo 분석
- AST parser
- dependency graph
- 함수 중요도 분석

### LLM 파이프라인
- Solar 추론 설계
- prompt chain
- skill extraction

### Backend
- vector db
- api
- pipeline orchestration

---

# 9. 개발 일정 (상반기)

## Phase 1 (1~4주)
- 스키마 정의
- 크롤러 구축
- GitHub 분석기

## Phase 2 (5~8주)
- Solar 추론 모듈
- 중간산출물 생성
- skill extraction

## Phase 3 (9~12주)
- JD 매칭
- 벡터DB
- API

## Phase 4
- 서비스화
- 포트폴리오화
- 데모

---

# 10. 확장 가능성

- 취업 매칭 서비스
- HR SaaS
- 기업 분석 AI
- 개발자 역량 추천 시스템

---

# END

