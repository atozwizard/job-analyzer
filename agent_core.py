import os
import asyncio
import requests
from bs4 import BeautifulSoup
import time
import shutil
import pathlib
from typing import List, Optional
from pydantic import BaseModel

# LangChain / LLM
from langchain_upstage import ChatUpstage, UpstageEmbeddings
try:
    from langchain_tavily import TavilySearchResults
except ImportError:
    from langchain_community.tools.tavily_search import TavilySearchResults

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- 데이터 모델 ---
# --- 데이터 모델 ---
class JobPosting(BaseModel):
    title: str
    company: str
    url: str
    platform: str
    content: Optional[str] = ""
    tech_stack: Optional[List[str]] = []

def extract_tech_keywords(text: str) -> List[str]:
    """간단한 키워드 매칭으로 기술 스택 추출 (LLM 비용 절감용)"""
    keywords = [
        "Python", "Java", "C++", "JavaScript", "TypeScript", "React", "Vue", "Node.js", "Spring", "Django", "Flask",
        "FastAPI", "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Git", "SQL", "NoSQL", "PyTorch", "TensorFlow",
        "LLM", "RAG", "LangChain", "NLP", "Computer Vision"
    ]
    found = []
    text_upper = text.upper()
    for k in keywords:
        if k.upper() in text_upper:
            found.append(k)
    return list(set(found))

# --- 스크래퍼 클래스들 (Scraper Classes) ---

class BaseScraper:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": "https://www.google.com/"
        }

class SaraminScraper(BaseScraper):
    def search_and_fetch(self, keyword: str, limit: int = 14) -> List[JobPosting]:
        print("🔎 [사람인] 검색 시작...")
        url = "https://www.saramin.co.kr/zf_user/search/recruit"
        params = {"searchword": keyword, "recruitSort": "relation", "recruitPageCount": limit + 10} # 넉넉히 요청
        jobs = []
        
        try:
            resp = requests.get(url, params=params, headers=self.headers)
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select(".item_recruit")
            
            for item in items[:limit]:
                try:
                    title_node = item.select_one(".job_tit a")
                    company_node = item.select_one(".corp_name a")
                    if not title_node: continue
                    
                    title = title_node.text.strip()
                    url_path = title_node["href"]
                    rec_idx = url_path.split("rec_idx=")[1].split("&")[0]
                    full_url = f"https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx={rec_idx}"
                    company = company_node.text.strip() if company_node else "Unknown"
                    
                    # DFS: 즉시 상세 내용 수집
                    content = self._get_content(full_url)
                    stack = extract_tech_keywords(content + " " + title)
                    
                    jobs.append(JobPosting(
                        title=title, company=company, url=full_url, platform="Saramin", content=content, tech_stack=stack
                    ))
                    time.sleep(0.5) # 속도 조절
                except Exception:
                    continue
        except Exception as e:
            print(f"⚠️ [사람인] 오류: {e}")
            
        return jobs

    def _get_content(self, url: str) -> str:
        try:
            resp = requests.get(url, headers=self.headers)
            soup = BeautifulSoup(resp.text, "html.parser")
            # iframe 처리 시도
            iframe = soup.select_one("iframe#iframe_content_0")
            if iframe:
                src = iframe.get("src")
                if src.startswith("//"): src = "https:" + src
                elif src.startswith("/"): src = "https://www.saramin.co.kr" + src
                resp = requests.get(src, headers=self.headers)
                soup = BeautifulSoup(resp.text, "html.parser")
            
            # 주요 텍스트 영역 추출 (user_content 등)
            content = soup.get_text(separator="\n", strip=True)
            return content[:3000] # 길이 제한
        except:
            return ""

class WantedScraper(BaseScraper):
    def search_and_fetch(self, keyword: str, limit: int = 14) -> List[JobPosting]:
        print("🔎 [원티드] 검색 시작...")
        # 원티드 검색 API는 Referer를 체크하는 경우가 많음
        headers = self.headers.copy()
        headers["Referer"] = "https://www.wanted.co.kr/"
        
        search_url = "https://www.wanted.co.kr/api/v4/search/jobs"
        params = {"query": keyword, "limit": limit}
        jobs = []
        
        try:
            resp = requests.get(search_url, params=params, headers=headers)
            if resp.status_code != 200:
                print(f"⚠️ [원티드] 상태 코드 오류: {resp.status_code}")
                return []
                
            data = resp.json()
            items = data.get("data", {}).get("jobs", [])
            
            if not items:
                print("⚠️ [원티드] 검색 결과가 비어있습니다.")
            
            for item in items:
                try:
                    job_id = str(item.get("id"))
                    url = f"https://www.wanted.co.kr/wd/{job_id}"
                    title = item.get("position")
                    company = item.get("company", {}).get("name")
                    
                    content = self._get_content(job_id)
                    stack = extract_tech_keywords(content + " " + title)
                    
                    jobs.append(JobPosting(
                        title=title, company=company, url=url, platform="Wanted", content=content, tech_stack=stack
                    ))
                    time.sleep(0.3)
                except Exception as e:
                     # print(f"⚠️ [원티드] 건별 파싱 오류: {e}")
                     continue
        except Exception as e:
            print(f"⚠️ [원티드] 크리티컬 오류: {e}")
            
        return jobs

    def _get_content(self, job_id: str) -> str:
        try:
            api_url = f"https://www.wanted.co.kr/api/v4/jobs/{job_id}"
            resp = requests.get(api_url, headers=self.headers)
            data = resp.json().get("job", {}).get("detail", {})
            
            return f"""
            주요업무: {data.get('main_tasks', '')}
            자격요건: {data.get('requirements', '')}
            우대사항: {data.get('preferred_points', '')}
            """.strip()[:3000]
        except:
            return ""

class JobKoreaScraper(BaseScraper):
    def search_and_fetch(self, keyword: str, limit: int = 14) -> List[JobPosting]:
        print("🔎 [잡코리아] 검색 시작...")
        url = "https://www.jobkorea.co.kr/Search/"
        params = {"stext": keyword}
        
        # 잡코리아는 봇 탐지가 심하므로 헤더 보강
        headers = self.headers.copy()
        headers["Referer"] = "https://www.jobkorea.co.kr/"
        headers["Host"] = "www.jobkorea.co.kr"
        
        jobs = []
        
        try:
            resp = requests.get(url, params=params, headers=headers)
            if resp.status_code != 200:
                print(f"⚠️ [잡코리아] 접속 차단 또는 오류 ({resp.status_code})")
                return []
                
            soup = BeautifulSoup(resp.text, "html.parser")
            # 선택자 수정 (최신 구조 반영 시도)
            items = soup.select(".list-default .list-post")
            
            if not items:
                # 다른 클래스 이름일 수도 있음
                items = soup.select(".recruit-info .list-item")

            count = 0
            for item in items:
                if count >= limit: break
                try:
                    # 타이틀/링크 추출 시도 (구조가 조금씩 다를 수 있음)
                    title_node = item.select_one(".post-list-corp .title") or item.select_one(".information-title .title")
                    company_node = item.select_one(".post-list-corp .name") or item.select_one(".corp-name a")
                    link_node = item.select_one(".post-list-info a") or item.select_one(".information-title a")
                    
                    if not title_node or not link_node: continue
                    
                    title = title_node.get("title") or title_node.text.strip()
                    company = company_node.get("title") or company_node.text.strip() if company_node else "Unknown"
                    link = link_node["href"]
                    
                    if not link.startswith("http"):
                        link = "https://www.jobkorea.co.kr" + link
                        
                    content = self._get_content(link)
                    stack = extract_tech_keywords(content + " " + title)
                    
                    jobs.append(JobPosting(
                        title=title, company=company, url=link, platform="JobKorea", content=content, tech_stack=stack
                    ))
                    count += 1
                    time.sleep(0.3)
                except Exception as e:
                    continue
        except Exception as e:
            print(f"⚠️ [잡코리아] 오류: {e}")
            
        return jobs
        
    def _get_content(self, url: str) -> str:
        try:
            resp = requests.get(url, headers=self.headers)
            resp.encoding = 'utf-8' # 인코딩 문제 방지
            soup = BeautifulSoup(resp.text, "html.parser")
            
            # 잡코리아 상세 페이지 구조 (art_recruitment 등)
            content_div = soup.select_one(".dlKv") or soup.select_one("iframe#gib_frame")
            
            if not content_div:
                # iframe인 경우
                 iframe = soup.select_one("iframe#gib_frame")
                 if iframe:
                     src = iframe["src"]
                     if src.startswith("//"): src = "https:" + src
                     resp_sub = requests.get(src, headers=self.headers)
                     soup_sub = BeautifulSoup(resp_sub.text, "html.parser")
                     return soup_sub.get_text(separator="\n", strip=True)[:3000]
            
            if(content_div):
                return content_div.get_text(separator="\n", strip=True)[:3000]
            
            return soup.get_text(separator="\n", strip=True)[:3000]
        except:
            return ""

# --- Selenium Scraper (Headless Chrome) ---
class SeleniumScraper:
    def __init__(self):
        self.driver = None

    def _setup_driver(self):
        """Colab/Local 환경에 맞는 Chrome Driver 설정"""
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        
        chrome_options = Options()
        chrome_options.add_argument('--headless') # 창 없이 실행
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
        except:
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                print(f"❌ Selenium Driver 설정 실패: {e}")
                self.driver = None

    def get_content(self, url: str) -> dict:
        if not self.driver:
            self._setup_driver()
        
        if not self.driver:
            return {"title": "", "content": ""}
            
        try:
            self.driver.get(url)
            self.driver.implicitly_wait(3)
            
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            
            page_title = soup.title.string.strip() if soup.title else ""
            
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
                
            content = soup.get_text(separator="\n", strip=True)
            return {"title": page_title, "content": content[:5000]}
        except Exception as e:
            print(f"⚠️ Selenium 접근 에러 ({url}): {e}")
            return {"title": "", "content": ""}
    
    def quit(self):
        if self.driver:
            self.driver.quit()

# --- 일반적인 상세 페이지 스크래퍼 (Tavily 결과용 + Selenium Fallback) ---
class GenericScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.selenium_scraper = None # 지연 초기화

    def get_content(self, url: str) -> dict:
        """URL 내용을 가져오고 제목과 본문을 추출 (Requests -> Selenium Fallback)"""
        # 1. Requests 시도
        try:
            headers = self.headers.copy()
            headers["Referer"] = "https://www.google.com/"
            
            resp = requests.get(url, headers=headers, timeout=5)
            
            # 403 Forbidden 등 차단 시 Selenium으로 전환
            if resp.status_code in [403, 401, 503]:
                raise Exception(f"Blocked (Status {resp.status_code})")
            
            if resp.status_code != 200: 
                return {"title": "", "content": ""}
            
            resp.encoding = resp.apparent_encoding
            soup = BeautifulSoup(resp.text, "html.parser")
            
            page_title = soup.title.string.strip() if soup.title else ""
            
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
                
            content = soup.get_text(separator="\n", strip=True)
            return {"title": page_title, "content": content[:5000]}
            
        except Exception as e:
            # 2. Selenium Fallback
            if not self.selenium_scraper:
                self.selenium_scraper = SeleniumScraper()
            
            return self.selenium_scraper.get_content(url)

class TavilyScraper(BaseScraper):
    def __init__(self, tavily_tool):
        super().__init__()
        self.tavily_tool = tavily_tool
        self.generic_scraper = GenericScraper()

    def search_and_fetch(self, keyword: str, limit: int = 5) -> List[JobPosting]:
        print("🔎 [Tavily Web Search] 추가 검색 및 DFS 탐색 시작 (Smart Fallback 적용)...")
        jobs = []
        
        # 1. Tavily 검색 수행 (제목, URL 포함)
        query = f"{keyword} 채용 공고 site:wanted.co.kr OR site:jobkorea.co.kr OR site:saramin.co.kr OR site:programmers.co.kr"
        try:
            results = self.tavily_tool.invoke(query)
            
            count = 0
            for res in results:
                if count >= limit: break
                
                url = res.get('url')
                api_title = res.get('content', '')[:50] 
                
                if not url: continue
                
                # DFS: 상세 페이지 내용 및 실제 제목 수집
                scraped = self.generic_scraper.get_content(url)
                full_content = scraped["content"]
                page_title = scraped["title"]
                
                if not full_content:
                    full_content = f"[Tavily Search Snippet]\n{res.get('content', '')}"
                
                # 제목/회사 파싱 로직
                final_title = page_title if page_title else "Tavily Result"
                company = "Unknown"
                
                separators = ["|", "-", ":", " - ", " | "]
                for sep in separators:
                    if sep in final_title:
                        parts = final_title.split(sep)
                        if "원티드" in final_title or "Wanted" in url:
                            company = parts[-1].strip()
                        elif "잡코리아" in final_title:
                            company = parts[0].strip()
                        elif "사람인" in final_title:
                            company = parts[0].strip()
                        else:
                            company = parts[0].strip() 
                        
                        final_title = final_title.replace(company, "").replace(sep, "").strip()
                        break
                
                platform = "Web"
                if "wanted.co.kr" in url: 
                    platform = "Wanted"
                    if company == "Unknown" and "-" in page_title: company = page_title.split("-")[-1].strip()
                elif "jobkorea.co.kr" in url: platform = "JobKorea"
                elif "saramin.co.kr" in url: platform = "Saramin"
                
                if len(company) > 20: company = "Unknown"

                jobs.append(JobPosting(
                    title=final_title, 
                    company=company, 
                    url=url, 
                    platform=f"Tavily-{platform}", 
                    content=full_content,
                    tech_stack=extract_tech_keywords(full_content)
                ))
                count += 1
                time.sleep(0.5)
                
        except Exception as e:
            print(f"⚠️ [Tavily] 검색 오류: {e}")
            
        # Selenium 종료 확인
        if self.generic_scraper.selenium_scraper:
             self.generic_scraper.selenium_scraper.quit()
            
        return jobs

class AgentCore:
    def __init__(self, upstage_api_key: str, tavily_api_key: str):
        self.upstage_api_key = upstage_api_key
        self.tavily_api_key = tavily_api_key
        
        self.llm = ChatUpstage(api_key=upstage_api_key, model="solar-pro")
        self.tavily = TavilySearchResults(api_key=tavily_api_key, k=5)
        self.embeddings = UpstageEmbeddings(api_key=upstage_api_key, model="solar-embedding-1-large")
        
        # 스크래퍼 초기화
        self.saramin = SaraminScraper()
        self.wanted = WantedScraper()
        self.jobkorea = JobKoreaScraper()
        self.tavily_scraper = TavilyScraper(self.tavily)

    # 스크래핑 기반 검색 (변경됨)
    async def search_jobs(self, keyword: str) -> List[JobPosting]:
        """
        사람인, 원티드, 잡코리아 + Tavily 웹 서치(보완)로 공고 수집 (DFS)
        """
        all_jobs = []
        
        # 1. Saramin (상대적으로 잘 됨)
        all_jobs.extend(self.saramin.search_and_fetch(keyword, limit=14))
        
        # 2. Wanted (API 차단 잦음)
        all_jobs.extend(self.wanted.search_and_fetch(keyword, limit=14))
        
        # 3. JobKorea (봇 탐지 심함)
        all_jobs.extend(self.jobkorea.search_and_fetch(keyword, limit=14))

        # 4. Tavily Web Search (보완책)
        # 웹상에 노출된 공고 페이지를 직접 찾아서 긁어옴
        # 부족한 수량을 채우거나, 위 사이트들이 막혔을 때 유용함
        all_jobs.extend(self.tavily_scraper.search_and_fetch(keyword, limit=10))
        
        print(f"✅ 총 {len(all_jobs)}개의 공고를 수집했습니다.")
        return all_jobs

    async def analyze_company(self, company_name: str) -> str:
        """
        기업 문화, 인재상, 고객사 솔루션 분석
        """
        print(f"🏢 기업 분석 중: {company_name}")
        query_general = f"{company_name} 기술 블로그 인재상 개발 문화 서비스 소개"
        results_general = await self.tavily.ainvoke(query_general)
        
        query_solutions = f"{company_name} 도입 사례 구축 사례 고객사 솔루션 client case studies"
        results_solutions = await self.tavily.ainvoke(query_solutions)
        
        context = f"--- [일반 정보] ---\n{str(results_general)}\n\n--- [고객사 도입/구축 사례] ---\n{str(results_solutions)}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            당신은 기업 분석 전문가입니다. 검색 결과를 바탕으로 해당 기업에 대해 상세히 분석해 주세요.
            [분석 항목]
            [분석 항목]
            1. **주요 서비스 및 제품**: 현재 무엇을 운영하거나 팔고 있는가?
            2. **고객사 솔루션 및 구축 사례**: 구체적인 고객사 이름과 적용된 분야(금융, 제조 등)를 명시할 것.
            3. 개발 문화 및 인재상
            4. 기술적 지향점
            """),
            ("human", "기업명: {company_name}\n검색 결과:\n{context}")
        ])
        chain = prompt | self.llm | StrOutputParser()
        return await chain.ainvoke({"company_name": company_name, "context": context})

    async def find_github_repo(self, company_name: str) -> str:
        query = f"{company_name} official GitHub repository"
        results = await self.tavily.ainvoke(query)
        for res in results:
            url = res.get('url', '')
            if "github.com" in url:
                return url
        return ""

    def clone_and_analyze_repo(self, repo_url: str) -> str:
        if not repo_url: return "❌ 저장소 URL 없음"
        target_dir = f"./temp_repo_{repo_url.split('/')[-1]}"
        try:
            from git import Repo
            if os.path.exists(target_dir): shutil.rmtree(target_dir)
            Repo.clone_from(repo_url, target_dir)
        except Exception as e:
            return f"❌ 클론 실패: {e}"

        all_content = ""
        try:
            ignore_dirs = {".git", "node_modules", "venv", "__pycache__"}
            ignore_exts = {".png", ".jpg", ".lock", ".pyc", ".class"}
            for path in pathlib.Path(target_dir).rglob("*"):
                if path.is_dir() or any(p in ignore_dirs for p in path.parts) or path.suffix in ignore_exts: continue
                try:
                    text = path.read_text(encoding='utf-8', errors='ignore')[:10000]
                    all_content += f"\n--- {path.name} ---\n{text}"
                except: pass
        except Exception as e:
            return f"❌ 파일 로드 오류: {e}"

        if len(all_content) > 100000: all_content = all_content[:100000] + "\n...(truncated)"

        prompt = ChatPromptTemplate.from_messages([
            ("system", "소스 코드를 분석하여 아키텍처, 기술 스택, 핵심 역량, 코드 품질을 분석하세요."),
            ("human", "{code_content}")
        ])
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({"code_content": all_content})
