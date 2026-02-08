# 💬 Conversation & Development Log

User와 Agent(Antigravity) 간의 전체 대화 및 개발 진행 기록입니다.

---

## 1️⃣ Session 1: 프로젝트 착수 및 초기 설계
**User Request**:
"채용 공고 분석 및 GitHub 저장소 분석을 위한 AI 에이전트를 만들고 싶습니다. LangGraph와 Upstage Solar를 사용해주세요."

**Actions**:
1.  **Project Setup**: `agent_core.py`, `agent_graph.py` 기본 구조 생성.
2.  **Scraper Implementation**: 사람인, 원티드, 잡코리아 스크래퍼(Requests 기반) 구현.
3.  **Tavily Search Integration**: 부족한 정보를 채우기 위한 웹 검색 도구 연동.

---

## 2️⃣ Session 2: 고도화 (Spec 2 & Robustness)
**User Request**:
1.  "스크래핑이 자주 막힙니다. 해결해주세요."
2.  "코드를 그냥 읽는 게 아니라, 비즈니스 가치와 연결해서 분석해주세요."
3.  "GitHub 주소를 못 찾으면 제가 직접 넣을 수 있게 해주세요."

**Actions**:
1.  **Selenium Integration**:
    *   `Requests` 실패(403) 시 `Selenium`으로 자동 전환되는 로직 구현.
    *   Colab 환경용 크롬 드라이버 설치 스크립트 추가.
2.  **Feature - Manual Repo URL**:
    *   `AgentState`에 `manual_repo_url` 추가.
    *   검색 전 사용자 입력을 우선 확인하도록 로직 수정.
3.  **Feature - Code-Biz Logic Mapper (Level 1~2)**:
    *   Python `ast` 모듈로 코드 구조 파싱 기능 추가.
    *   `UpstageEmbeddings` 도입 준비.

---

## 3️⃣ Session 3: 심층 분석 및 최적화 (Current)
**User Request**:
"채용공고 스크래핑 시 상세 페이지로 들어가야 합니다(DFS). 기업 분석 때도 솔루션 페이지를 깊게 파주세요."
"토큰을 아끼기 위해 데이터를 구조화해서 LLM에 넣어주세요."

**Actions & Reasoning**:

### 🗣️ DFS 구현 논의
*   **User**: "채용공고 상세 페이지 내용을 DFS로 긁어오나요?"
*   **Agent**: "네, 현재 `search_and_fetch` 구조가 목록 수집 후 URL을 방문(Visit)하여 본문을 가져오도록 되어 있어 이미 구현된 상태입니다."

### 🗣️ 기업 분석 심층화 (Deep Dive)
*   **User**: "기업 분석 시에도 파트너사/솔루션 페이지가 보이면 DFS로 들어가세요."
*   **Agent**:
    *   `analyze_company_node` 수정.
    *   Tavily 검색 결과 중 'solution', 'case study' 관련 URL 식별.
    *   `GenericScraper`를 재사용하여 해당 URL 본문 추출 후 분석 컨텍스트에 추가.

### 🗣️ 리팩토링 및 토큰 최적화 (Structure-First)
*   **User**: "함수/클래스 구조화하고, LLM 입력 전 데이터를 정리해서 토큰을 아낍시다."
*   **Agent**:
    *   **Refactoring**: `analysis_utils.py` 생성. 비대해진 `agent_graph.py`에서 분석 로직 분리.
    *   **Optimization Strategy**:
        1.  **Structure Parsing**: 파일 트리와 함수 서명만 먼저 추출 (10만 토큰 -> 2천 토큰).
        2.  **Semantic Code Selection**: Solar Embedding으로 '비즈니스 키워드'와 연관된 함수 본문만 발췌.
        3.  **Efficient Context**: LLM에게 "전체 숲(구조)"과 "핵심 나무(관련 코드)"만 제공.

### 🗣️ 문서화 (Documentation)
*   **User**: "리드미 파일에 모든 개발 내용과 시퀀스를 넣어주세요."
*   **Agent**: README.md를 기술 문서로 전면 개편.
*   **User**: "개발 내용과 대화 내용은 다릅니다. 대화 로그는 별도로 처음부터 기록해 주세요."
*   **Agent**:
    *   `README.md`: 순수 기술 문서 및 기능 명세서로 복원.
    *   `conversation_log.md`: 현재 보고 계신 이 파일로, 대화의 흐름을 별도 기록.

---

## 🏁 Current Status (최종 상태)
모든 요청 사항(Selenium, Manual Fallback, DFS Deep Dive, Token Optimization, Refactoring)이 구현 완료되었으며, 문서는 목적에 맞게 분리되었습니다.
1.  **시스템 사용법 및 스펙** 👉 `README.md`
2.  **개발 여정 및 대화 기록** 👉 `conversation_log.md`
