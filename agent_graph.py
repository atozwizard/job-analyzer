import shutil
import pathlib
import operator
import ast
from typing import TypedDict, Annotated, List, Union

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_upstage import ChatUpstage, UpstageEmbeddings
# Tavily Import (버전 호환성을 위한 분기 처리)
try:
    from langchain_tavily import TavilySearchResults
except ImportError:
    from langchain_community.tools.tavily_search import TavilySearchResults

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END

# LangSmith Tracing
from langsmith import traceable

# Internal Modules
from agent_core import GenericScraper
from analysis_utils import CodeAnalyzer

# --- 상태 정의 (State Definition) ---
class AgentState(TypedDict):
    # 입력 (Input)
    company_name: str
    job_detail: str
    manual_repo_url: str # 수동 입력 지원
    
    # 중간 산출물 (Intermediate Outputs)
    company_analysis: str
    repo_url: str
    repo_analysis: str
    
    # 최종 산출물 (Final Output)
    final_report: str
    
    # 통계 정보 (For Visualization)
    stats: dict
    keywords: dict # { "tech": [], "culture": [], "job": [] }
    
    # 메시지 로그 (Optional debug)
    messages: Annotated[List[BaseMessage], operator.add]

# --- 노드 구현 (Node Implementations) ---

class AgentGraph:
    def __init__(self, upstage_api_key: str, tavily_api_key: str, checkpointer=None):
        self.upstage_api_key = upstage_api_key
        self.llm = ChatUpstage(api_key=upstage_api_key, model="solar-pro")
        self.tavily = TavilySearchResults(api_key=tavily_api_key, k=5)
        
        # Helpers
        self.scraper = GenericScraper()
        self.code_analyzer = CodeAnalyzer(upstage_api_key)
        
        # 그래프 빌드
        self.graph = self._build_graph(checkpointer)

    @traceable(run_type="tool", name="CompanyAnalysisNode")
    async def analyze_company_node(self, state: AgentState):
        """기업 분석 노드: 기업 문화 + (DFS) 솔루션 심층 탐색"""
        company_name = state["company_name"]
        print(f"🏢 [CompanyAnalyst] 분석 중: {company_name}")
        
        # 1. 기업 일반 정보
        query_general = f"{company_name} 기술 블로그 인재상 개발 문화 서비스 소개"
        results_general = await self.tavily.ainvoke(query_general)
        
        # 2. 고객사 구축 사례 + DFS(심층 탐색)
        query_solutions = f"{company_name} 도입 사례 구축 사례 고객사 솔루션 client case studies"
        results_solutions = await self.tavily.ainvoke(query_solutions)
        
        # DFS: 주요 솔루션 페이지 긁어오기
        deep_content = ""
        visited_urls = []
        for res in results_solutions[:2]: # 상위 2개만 깊이 탐색
            url = res.get('url')
            if url and url not in visited_urls:
                print(f"  ↳ 🔍 DFS Deep Dive: {url}")
                try:
                    scraped = self.scraper.get_content(url)
                    if scraped['content']:
                        deep_content += f"\n[Deep Dive: {scraped['title']}]\n{scraped['content'][:2000]}\n"
                        visited_urls.append(url)
                except: pass

        context = f"--- [General Info] ---\n{str(results_general)}\n\n--- [Client Solutions Search] ---\n{str(results_solutions)}\n\n--- [DFS Deep Content] ---\n{deep_content}"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            You are an expert Company Analyst. Analyze the search results to extract:
            1. Core Services & Products.
            2. **Client Solutions & Case Studies**: How they apply their tech to other businesses. (Use the [DFS Deep Content] for details)
            3. Engineering Culture & Talent Values.
            4. Technical Direction.
            
            Finally, append a line at the very end:
            [Keywords]: term1, term2, term3, term4, term5 (Extract 5 key terms about culture/business)
            """),
            ("human", "Company: {company_name}\nContext:\n{context}")
        ])
        chain = prompt | self.llm | StrOutputParser()
        analysis = await chain.ainvoke({"company_name": company_name, "context": context})
        
        # 키워드 파싱
        culture_keywords = []
        if "[Keywords]:" in analysis:
            try:
                line = analysis.split("[Keywords]:")[1].strip()
                culture_keywords = [k.strip() for k in line.split(",") if k.strip()]
            except: pass
        
        doc_count = len(results_general) + len(results_solutions) + len(visited_urls)
        
        return {
            "company_analysis": analysis, 
            "stats": {"doc_pages": doc_count},
            "keywords": {"culture": culture_keywords}
        }

    @traceable(run_type="tool", name="RepoAnalysisNode")
    async def analyze_repo_node(self, state: AgentState):
        """저장소 분석 노드: GitHub 검색 -> (CodeAnalyzer) -> 구조화 분석"""
        company_name = state["company_name"]
        manual_url = state.get("manual_repo_url", "")
        repo_url = ""
        
        # 1. URL 확보 (수동 -> 자동)
        if manual_url and "github.com" in manual_url:
            print(f"⌨️ [RepoAnalyst] 수동 입력 URL 사용: {manual_url}")
            repo_url = manual_url
        else:
            print(f"💻 [RepoAnalyst] 저장소 탐색 중: {company_name}")
            query = f"{company_name} official GitHub repository"
            results = await self.tavily.ainvoke(query)
            
            for res in results:
                url = res.get('url', '')
                if "github.com" in url and "topics" not in url:
                    repo_url = url
                    break
            
            if not repo_url:
                 # 2차 검색
                 results_v2 = await self.tavily.ainvoke(f"{company_name} tech blog github organization")
                 for res in results_v2:
                    url = res.get('url', '')
                    if "github.com" in url:
                        repo_url = url
                        break

        if not repo_url:
            return {"repo_url": "Not Found", "repo_analysis": "GitHub 저장소를 찾을 수 없습니다.", "stats": state.get("stats", {})}
        
        # 2. Code Analysis (using analysis_utils)
        print(f"⬇️ [RepoAnalyst] Analyzing {repo_url} with Structure-First Strategy...")
        company_context = state.get('company_analysis', '')
        
        # Clone
        target_dir = self.code_analyzer.clone_repo(repo_url)
        if not target_dir:
             return {"repo_url": repo_url, "repo_analysis": "Clone Failed"}
        
        # Parse Structure & Tech
        structure_summary, ast_items, file_count, tech_keywords = self.code_analyzer.parse_code_structure(target_dir)
        
        # Semantic Code Body Retrieval
        relevant_code = self.code_analyzer.get_relevant_code_bodies(ast_items, company_context, top_k=5)
        
        # Final LLM Analysis (Token Optimized)
        print("🧠 [RepoAnalyst] Generating Logic Map...")
        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            You are a Senior Software Architect. Analyze the codebase using the provided Structure and Key Code Segments.
            
            Input Data:
            - **Structure**: File tree and function signatures. (Use this to understand Architecture)
            - **Key Code**: Actual code bodies relevant to the company's business. (Use this for Logic Map)
            
            Output Format:
            1. Architecture & Tech Stack (Inferred from Structure)
            2. **Code-Biz Logic Map**: Link the 'Key Code' functions to business values. (e.g., "The `process_payment` function found in `payments.py` supports the goal of Reliability...")
            3. Code Quality & Key Skills
            """),
            ("human", """
            [Structure Summary]
            {structure}
            
            [Key Code Segments (Semantic Matched)]
            {relevant_code}
            """)
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        try:
            analysis_result = await chain.ainvoke({
                "structure": structure_summary[:20000], # Limit structure length
                "relevant_code": relevant_code
            })
        except Exception as e:
            analysis_result = f"Analysis Failed: {e}"
            
        # Cleanup
        self.code_analyzer.cleanup(target_dir)
        
        # Update State
        new_stats = state.get("stats", {})
        new_stats["repo_files"] = file_count
        new_keywords = state.get("keywords", {})
        new_keywords["tech"] = tech_keywords
        
        return {
            "repo_url": repo_url, 
            "repo_analysis": analysis_result, 
            "stats": new_stats,
            "keywords": new_keywords
        }

    @traceable(run_type="tool", name="ReportWriterNode")
    async def write_report_node(self, state: AgentState):
        """리포트 작성 노드"""
        print("📝 [ReportWriter] 최종 리포트 작성 중...")
        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            You are a Career Consultant. Synthesize the analysis into a final report.
            
            Structure:
            1. **Job Analysis** (직무 핵심 분석)
            2. **Business & Product Analysis** (비즈니스/솔루션 분석 - Include the DFS findings)
            3. **Code-Biz Alignment Map** (코드-비즈니스 논리 매핑)
            4. Verified Tech Skills & Gap Analysis
            5. Strategic Preparation Guide
            
            **Visualization**:
            At the end of 'Code-Biz Alignment Map', generate a **Mermaid.js** diagram (graph TD) visualizing the logic flow.
            """),
            ("human", """
            [Job Requirements]
            {job_detail}
            
            [Company Analysis]
            {company_analysis}
            
            [Repo Analysis]
            {repo_analysis}
            """)
        ])
        chain = prompt | self.llm | StrOutputParser()
        report = await chain.ainvoke({
            "job_detail": state['job_detail'],
            "company_analysis": state['company_analysis'],
            "repo_analysis": state['repo_analysis']
        })
        return {"final_report": report}

    def _build_graph(self, checkpointer):
        # Sequential Flow
        workflow_seq = StateGraph(AgentState)
        workflow_seq.add_node("company_analyst", self.analyze_company_node)
        workflow_seq.add_node("repo_analyst", self.analyze_repo_node)
        workflow_seq.add_node("report_writer", self.write_report_node)
        
        workflow_seq.set_entry_point("company_analyst")
        workflow_seq.add_edge("company_analyst", "repo_analyst")
        workflow_seq.add_edge("repo_analyst", "report_writer")
        workflow_seq.add_edge("report_writer", END)
        
        return workflow_seq.compile(checkpointer=checkpointer)
