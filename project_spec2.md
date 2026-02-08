이 문서는 프로젝트의 핵심 엔진이 될 Code Structure & Biz-Logic Analyzer의 설계도입니다.

📋 프로젝트 기능 명세서: Code-Biz Logic Mapper
1. 개요 (Overview)
본 모듈은 GitHub 저장소를 단순 텍스트로 읽는 기존 방식을 탈피하여, **AST(정적 분석)**를 통해 코드의 구조를 파악하고, 이를 **비즈니스 컨텍스트(기업 솔루션/리드미)**와 결합하여 "코드가 작성된 목적과 비즈니스적 가치"를 도출하는 것을 목적으로 한다.

2. 시스템 아키텍처 (System Architecture)
시스템은 크게 수집 → 구조화 → 비즈니스 매핑 → 요약/시각화의 4단계로 구성된다.

3. 주요 기능 요구사항 (Functional Requirements)
F1. 구조적 코드 추출 (AST-based Extraction)
파일 트리 생성: 전체 레포지토리의 디렉토리 구조를 트리 형태로 스캔한다.

함수/클래스 단위 분리: ast 라이브러리를 사용하여 모든 파이썬 파일에서 다음 정보를 추출한다.

함수명(Name), 매개변수(Arguments), 반환 타입(Return Type)

독스트링(Docstring) 및 주석

의존성 분석: requirements.txt 또는 pyproject.toml을 파싱하여 사용된 라이브러리 목록을 추출한다.

F2. 비즈니스 컨텍스트 정제 (Context Trimming)
홈페이지/솔루션 페이지 트리밍: 타블리(Tavily)로 수집한 방대한 웹 데이터를 LLM이 읽기 좋게 구조화된 텍스트로 요약한다.

핵심 도메인 도출: 해당 기업이 해결하려는 핵심 비즈니스 문제(예: 실시간 결제, AI 추천 엔진 등)를 정의한다.

F3. 하이브리드 추론 엔진 (Logic Matching)
규칙 기반 1차 필터링: 특정 키워드나 라이브러리 사용 여부로 함수의 목적을 1차 분류한다.

LLM 기반 의미론적 분석: 구조화된 함수 정보와 비즈니스 컨텍스트를 LLM(Solar Pro 2)에 전달하여 **"왜 이 함수가 이 비즈니스 로직에 필요한가"**를 도출한다.

4. 출력 규격 (Output Specification)
O1. 시각화 (Visualization)
File Tree: 프로젝트의 폴더 계층 구조 출력.

Mermaid Diagram: 함수 간의 참조 관계 및 비즈니스 흐름을 순서도(Sequence Diagram)로 생성.

O2. 분석 리포트 (JSON/Markdown)
JSON
{
  "function_name": "process_payment_v2",
  "technical_spec": "Async function using Redis for idempotency",
  "business_purpose": "결제 중복 방지 및 트랜잭션 안정성 확보 (기업 솔루션 페이지의 '신뢰성' 가치와 연결됨)",
  "related_docs": "README.md L45-L50"
}
5. 기술 스택 (Technical Stacks)
Language: Python 3.10+

Analysis: ast, pathlib

LLM: Upstage Solar Pro 2

Formatters: Black (코드 정규화용)

Visualization: Mermaid.js

💡 PM의 추가 제언 (회의록 보완)
회의록에서 언급하신 **"LLM에게 통째로 떠안기지 않고 뜯어서 갖다준다"**는 전략은 매우 훌륭합니다. 이를 위해 '코드 덩어리(Chunking)' 전략을 다음과 같이 구체화하세요.

Level 1: requirements.txt 분석 (전체 기술 스택 파악)

Level 2: README.md + Main 함수 분석 (전체 아키텍처 파악)

Level 3: 핵심 비즈니스 로직이 담긴 파일들만 ast 분석 (상세 분석)

이렇게 계층적으로 접근하면 토큰 비용을 70% 이상 절감하면서도 결과의 정확도는 훨씬 높일 수 있습니다.