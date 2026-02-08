# 🕵️‍♂️ AI Job & Repo Analyzer (Agentic System)

**LangGraph + Upstage Solar Pro + Semantic Embeddings**를 활용하여 채용 공고(JD)와 기업 코드를 심층 분석하는 지능형 에이전트 시스템입니다.
단순한 키워드 매칭을 넘어, **코드의 구조(AST)**와 **의미(Embedding)**를 파악하여 "이 코드가 비즈니스에 어떤 가치를 제공하는지" 논리적으로 추론합니다.

---

## 🛠️ 기술 스택 (Tech Stack)

| 구분 | 기술 / 라이브러리 | 역할 |
|---|---|---|
| **LLM** | **Upstage Solar Pro** | 고성능 추론 및 리포트 작성 |
| **Embedding** | **Solar Embeddings** | 코드-비즈니스 의미론적 유사도(Semantic Similarity) 계산 |
| **Orchestration** | **LangChain**, **LangGraph** | 에이전트 상태 관리 및 순차적 워크플로 제어 |
| **Analysis** | **Python AST** | 코드 구문 트리 파싱 (Function/Class Signature 추출) |
| **Analysis** | **Scikit-Learn** | 코사인 유사도 연산 |
| **Scraping** | **Selenium (Headless)** | 동적 페이지 및 봇 차단(403) 우회 |
| **Scraping** | **Tavily API** | 실시간 웹 검색 및 딥 다이브(Deep Dive) 소스 확보 |
| **Visualization** | **Mermaid.js** | 로직 흐름도 시각화 |
| **Visualization** | **NetworkX / Matplotlib** | 3D 지식 그래프 생성 |

---

## 🏗️ 시스템 아키텍처 (Architecture)

이 시스템은 **Sequential Agent Pattern**을 따르며, 3개의 주요 노드가 파이프라인 형태로 동작합니다.

```mermaid
graph LR
    UserInput((User Input)) --> Node1[Company Analyst]
    Node1 --> Node2[Repo Analyst]
    Node2 --> Node3[Report Writer]
    Node3 --> Result((Final Report))

    subgraph "1. Company Analysis"
        Node1 -- "Tavily Search" --> Search[Web Search]
        Search -- "DFS Scraping" --> Deep[Solution/Case Study Pages]
    end

    subgraph "2. Code Analysis"
        Node2 -- "Git Clone" --> Code[Source Code]
        Code -- "AST Parsing" --> Structure[Function Signatures]
        Code -- "Solar Embedding" --> Semantic[Key Code Bodies]
        Structure & Semantic --> Mapper[Code-Biz Logic Mapper]
    end
```

### 핵심 모듈 설명
1.  **`agent_core.py` (수집 엔진)**
    *   **Multi-Strategy Scraping**: `GenericScraper`는 기본적으로 가벼운 `requests`를 사용하되, 실패 시 자동으로 무거운 `Selenium`으로 전환하여 데이터 수집 성공률을 극대화합니다.
    *   **DFS Logic**: 채용 사이트 목록에서 상세 페이지로 진입하여 전체 텍스트를 확보합니다.

2.  **`analysis_utils.py` (분석 엔진)**
    *   **Structure-First Approach**: 대형 저장소 분석 시 토큰 낭비를 막기 위해, 파일 트리와 함수 선언부(Signature)만 먼저 파악합니다.
    *   **Semantic Zoom-in**: 기업의 비즈니스 목표(Context)와 유사도가 높은 핵심 코드만 `Solar Embeddings`로 선별하여 LLM에 제공합니다.

3.  **`agent_graph.py` (제어 타워)**
    *   **AgentState**: 각 단계를 거치며 풍부해지는 데이터 컨텍스트를 관리합니다.
    *   **Fallback Mechanism**: GitHub 주소 자동 탐색 실패 시 사용자가 수동 입력한 URL을 우선 처리합니다.

---

## ✨ 주요 기능 (Key Features)

### 1. 🔍 딥 다이브 기업 분석 (DFS Company Analysis)
*   **기능**: 기업 이름을 입력하면 기술 블로그, 인재상뿐만 아니라 **솔루션 구축 사례 페이지**까지 찾아들어가(DFS) 상세 내용을 긁어옵니다.
*   **효과**: "금융권 프로젝트 경험 우대"라는 단순 문구 대신, "A은행 차세대 시스템에 Kafka 기반 데이터 파이프라인 구축 사례 보유"와 같은 구체적 맥락을 파악합니다.

### 2. 🧬 Code-Biz 로직 매퍼 (Logic Mapper)
*   **기능**: "이 함수가 왜 존재하는가?"를 비즈니스 관점에서 해석합니다.
*   **원리**:
    1.  **AST**: `PaymentController` 클래스 구조 파악.
    2.  **Embedding**: "User Trust"라는 기업 가치와 `verify_transaction()` 함수의 벡터 유사도 매칭.
    3.  **Inference**: "이 트랜잭션 검증 로직은 기업의 핵심 가치인 '고객 신뢰'를 기술적으로 보증하는 장치임"이라고 분석.

### 3. 🛡️ 견고한 스크래핑 (Robust Scraping)
*   **기능**: 잡코리아, 원티드 등 봇 탐지가 엄격한 사이트에서도 멈추지 않습니다.
*   **방식**: 403 Forbidden 에러 감지 시 즉시 Headless Chrome(Selenium)을 띄워 사람처럼 데이터를 가져옵니다.

---

## 📂 프로젝트 구조 (Project Structure)

```text
job_analyzer/
├── agent_core.py       # 스크래퍼 모음 (Saramin, Wanted, Selenium 등)
├── analysis_utils.py   # 코드 분석 유틸 (AST 파서, 임베딩 로직)
├── agent_graph.py      # LangGraph 워크플로 정의
├── main.ipynb          # 실행용 주피터 노트북 (UI 및 시각화 포함)
└── README.md           # 프로젝트 설명서
```

---

## 🚀 실행 방법 (Usage)

1.  **Google Colab** 또는 로컬 Jupyter 환경에서 `main.ipynb`를 엽니다.
2.  필요한 라이브러리를 설치합니다 (첫 번째 셀 실행).
3.  `UPSTAGE_API_KEY`와 `TAVILY_API_KEY`를 설정합니다.
4.  분석하고 싶은 **직무 키워드**(예: "LLM Engineer")를 입력합니다.
5.  검색된 공고 중 하나를 선택하면 에이전트가 동작을 시작합니다.
    *   *GitHub 주소를 못 찾으면 수동 입력창이 활성화됩니다.*
