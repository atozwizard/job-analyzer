"""
Enterprise Crawler Module

DFS 기업 크롤링 모듈로 기업의 실제 기술역량을 심층 분석합니다.

핵심 기능:
- 기업 공식 사이트 DFS 탐색
- 기술 블로그, 솔루션 페이지, 프로덕션 페이지 크롤링
- 구조화된 페이지 추출 (JSON 변환)
- 중간 산출물 생성 (company_raw.json)
"""

import os
import time
import json
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from requests.exceptions import RequestException
from dataclasses import dataclass, asdict


# 기업 페이지 스키마
@dataclass
class EnterprisePage:
    """기업 페이지 구조화된 데이터 스키마"""

    source: str  # tech_blog, solution_page, product_page, case_study
    company: str
    url: str
    title: str
    tech_stack: List[str] = None
    domain: List[str] = None
    products: List[str] = None
    architecture_keywords: List[str] = None
    engineering_values: List[str] = None
    required_skills: List[str] = None
    hiring_signals: List[str] = None
    content: str = ""

    def __post_init__(self):
        if self.tech_stack is None:
            self.tech_stack = []
        if self.domain is None:
            self.domain = []
        if self.products is None:
            self.products = []
        if self.architecture_keywords is None:
            self.architecture_keywords = []
        if self.engineering_values is None:
            self.engineering_values = []
        if self.required_skills is None:
            self.required_skills = []
        if self.hiring_signals is None:
            self.hiring_signals = []


class EnterpriseCrawler:
    """DFS 기업 크롤링 엔진"""

    def __init__(
        self, base_url: str, company_name: str, max_depth: int = 3, timeout: int = 10
    ):
        self.base_url = base_url
        self.company_name = company_name
        self.max_depth = max_depth
        self.timeout = timeout
        self.visited = set()
        self.pages = []
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ko-KR,ko;q=0.8,en-US;q=0.5,en;q=0.3",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "keep-alive",
            }
        )

    def is_valid_url(self, url: str) -> bool:
        """URL이 유효하고 기업 도메인 내에 있는지 확인"""
        parsed = urlparse(url)
        base_parsed = urlparse(self.base_url)
        return parsed.netloc == base_parsed.netloc and not parsed.fragment

    def extract_links(self, url: str, soup: BeautifulSoup) -> List[str]:
        """페이지에서 유효한 링크 추출"""
        links = []
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            # 상대 경로를 절대 경로로 변환
            if href.startswith("/"):
                href = urljoin(url, href)
            # URL 유효성 검사
            if self.is_valid_url(href):
                links.append(href)
        return links

    def classify_page(self, url: str, soup: BeautifulSoup) -> str:
        """페이지 유형 분류"""
        # URL 패턴 기반 분류
        if any(
            keyword in url.lower()
            for keyword in ["blog", "tech", "engineering", "news"]
        ):
            return "tech_blog"
        elif any(
            keyword in url.lower() for keyword in ["solution", "product", "service"]
        ):
            return "solution_page"
        elif any(keyword in url.lower() for keyword in ["case", "customer", "success"]):
            return "case_study"
        else:
            return "product_page"

    def extract_content(self, url: str, soup: BeautifulSoup) -> Dict:
        """페이지 내용 추출"""
        content = {
            "source": "",
            "company": self.company_name,
            "url": url,
            "title": "",
            "tech_stack": [],
            "domain": [],
            "products": [],
            "architecture_keywords": [],
            "engineering_values": [],
            "required_skills": [],
            "hiring_signals": [],
            "content": "",
        }

        # 제목 추출
        title_tag = soup.find(["h1", "title"])
        if title_tag:
            content["title"] = title_tag.get_text(strip=True)

        # 본문 내용 추출
        body = soup.find("body")
        if body:
            content["content"] = body.get_text(strip=True, separator=" ")

        # 기술 스택 추출 (키워드 기반)
        tech_keywords = [
            "Python",
            "Java",
            "JavaScript",
            "TypeScript",
            "React",
            "Vue",
            "Node.js",
            "Spring",
            "Django",
            "Flask",
            "FastAPI",
            "AWS",
            "GCP",
            "Azure",
            "Docker",
            "Kubernetes",
            "Git",
            "SQL",
            "NoSQL",
            "MongoDB",
            "PostgreSQL",
            "MySQL",
            "Redis",
            "Kafka",
            "Elasticsearch",
            "TensorFlow",
            "PyTorch",
            "LangChain",
            "OpenAI",
            "AI",
            "Machine Learning",
            "Deep Learning",
            "NLP",
            "Computer Vision",
        ]

        for keyword in tech_keywords:
            if keyword.lower() in content["content"].lower():
                content["tech_stack"].append(keyword)

        # 도메인 추출
        domain_keywords = [
            "fintech",
            "finance",
            "banking",
            "insurance",
            "healthcare",
            "medical",
            "ecommerce",
            "retail",
            "logistics",
            "supply chain",
            "education",
            "edtech",
            "gaming",
            "entertainment",
            "media",
            "travel",
            "hospitality",
            "real estate",
            "manufacturing",
            "industrial",
            "energy",
            "utilities",
            "telecommunications",
            "saas",
            "software",
            "technology",
            "ai",
            "machine learning",
            "data science",
        ]

        for keyword in domain_keywords:
            if keyword in content["content"].lower():
                content["domain"].append(keyword)

        # 제품 추출
        product_keywords = [
            "platform",
            "system",
            "solution",
            "application",
            "tool",
            "framework",
            "service",
            "product",
            "app",
            "software",
            "suite",
            "engine",
        ]

        for keyword in product_keywords:
            if keyword in content["content"].lower():
                content["products"].append(keyword)

        # 아키텍처 키워드 추출
        architecture_keywords = [
            "microservices",
            "monolithic",
            "serverless",
            "cloud-native",
            "distributed",
            "scalable",
            "high-performance",
            "real-time",
            "event-driven",
            "api-first",
            "containerized",
            "orchestrated",
            "kubernetes",
            "docker",
            "aws",
            "gcp",
            "azure",
        ]

        for keyword in architecture_keywords:
            if keyword in content["content"].lower():
                content["architecture_keywords"].append(keyword)

        # 엔지니어링 가치 추출
        engineering_values = [
            "agile",
            "scrum",
            "devops",
            "ci/cd",
            "continuous integration",
            "continuous deployment",
            "test-driven development",
            "tdd",
            "code review",
            "pair programming",
            "technical debt",
            "refactoring",
            "automation",
            "monitoring",
            "observability",
            "incident response",
        ]

        for keyword in engineering_values:
            if keyword in content["content"].lower():
                content["engineering_values"].append(keyword)

        # 요구 역량 추출
        required_skills = [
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

        for keyword in required_skills:
            if keyword in content["content"].lower():
                content["required_skills"].append(keyword)

        # 채용 시그널 추출
        hiring_signals = [
            "hiring",
            "careers",
            "join us",
            "we are hiring",
            "open positions",
            "job opening",
            "new hire",
            "team expansion",
            "growth",
            "scaling",
        ]

        for keyword in hiring_signals:
            if keyword in content["content"].lower():
                content["hiring_signals"].append(keyword)

        return content

    def crawl_page(self, url: str, depth: int) -> Optional[EnterprisePage]:
        """단일 페이지 크롤링"""
        if url in self.visited or depth > self.max_depth:
            return None

        self.visited.add(url)

        try:
            print(f"🔍 Crawling: {url} (depth: {depth})")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # 페이지 분류
            page_type = self.classify_page(url, soup)

            # 내용 추출
            content = self.extract_content(url, soup)
            content["source"] = page_type

            # EnterprisePage 객체 생성
            page = EnterprisePage(**content)

            # 링크 추출 및 재귀 크롤링
            if depth < self.max_depth:
                links = self.extract_links(url, soup)
                for link in links:
                    if link not in self.visited:
                        sub_page = self.crawl_page(link, depth + 1)
                        if sub_page:
                            self.pages.append(sub_page)

            return page

        except RequestException as e:
            print(f"❌ Error crawling {url}: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return None

    def crawl_enterprise(self) -> List[EnterprisePage]:
        """기업 전체 크롤링"""
        print(f"🚀 Starting enterprise crawl for {self.company_name}")
        print(f"📍 Base URL: {self.base_url}")
        print(f"🔄 Max Depth: {self.max_depth}")

        # 시작 페이지 크롤링
        start_page = self.crawl_page(self.base_url, 1)
        if start_page:
            self.pages.append(start_page)

        print(f"✅ Crawl completed. Found {len(self.pages)} pages.")
        return self.pages

    def save_to_json(self, filepath: str = "company_raw.json"):
        """크롤링 결과를 JSON 파일로 저장"""
        pages_data = [asdict(page) for page in self.pages]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(pages_data, f, ensure_ascii=False, indent=2)
        print(f"📄 Saved to {filepath}")


def main():
    """테스트용 메인 함수"""
    # 테스트 기업 (실제 기업으로 변경 필요)
    test_company = "Example Company"
    test_url = "https://www.example.com"

    crawler = EnterpriseCrawler(
        base_url=test_url, company_name=test_company, max_depth=2
    )
    pages = crawler.crawl_enterprise()

    # 결과 출력
    print(f"\n📊 Crawl Results:")
    print(f"📊 Total Pages: {len(pages)}")
    for i, page in enumerate(pages, 1):
        print(f"\n{i}. {page.title}")
        print(f"   URL: {page.url}")
        print(f"   Source: {page.source}")
        print(f"   Tech Stack: {', '.join(page.tech_stack)}")
        print(f"   Domain: {', '.join(page.domain)}")

    # JSON 저장
    crawler.save_to_json()


if __name__ == "__main__":
    main()
