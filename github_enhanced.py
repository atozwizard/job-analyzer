"""
GitHub Enhanced Analysis Module

GitHub 저장소 분석 강화 모듈로 중요도 계산 및 조율자 함수 탐지 기능을 추가합니다.

핵심 기능:
- 중요도 계산 로직 (import 사용량 + 다른 함수 호출수 + 파일 중심성 + 비즈니스 키워드 + entrypoint 여부)
- 조율자 함수 탐지 (여러 모듈 import + 여러 함수 호출 + return 구조 복잡 + pipeline 역할)
- 코드 구조적 분석 (함수단위 분석 + 비즈니스적 관점에서 코드 작성 이유 추출)
"""

import os
import ast
import shutil
import pathlib
import time
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import json
from pathlib import Path


# 코드 분석 결과 스키마
@dataclass
class FunctionAnalysis:
    """함수 분석 결과"""

    name: str
    docstring: str
    parameters: List[str]
    return_type: str
    imports: List[str]
    called_functions: List[str]
    complexity: int
    business_keywords: List[str]
    importance_score: float
    is_orchestrator: bool
    file_path: str


@dataclass
class RepositoryAnalysisResult:
    """저장소 분석 최종 결과"""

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
    function_analyses: List[FunctionAnalysis]
    source_url: str
    analysis_date: str


class GitHubEnhancedAnalyzer:
    """GitHub 저장소 분석 강화 엔진"""

    def __init__(self, upstage_api_key: str):
        self.upstage_api_key = upstage_api_key
        self.business_keywords = [
            "payment",
            "transaction",
            "user",
            "auth",
            "login",
            "register",
            "order",
            "cart",
            "checkout",
            "product",
            "inventory",
            "stock",
            "customer",
            "client",
            "account",
            "profile",
            "dashboard",
            "admin",
            "report",
            "analytics",
            "statistics",
            "metric",
            "log",
            "audit",
            "notification",
            "email",
            "sms",
            "push",
            "alert",
            "message",
            "search",
            "filter",
            "sort",
            "pagination",
            "navigation",
            "routing",
            "upload",
            "download",
            "file",
            "image",
            "video",
            "media",
            "api",
            "endpoint",
            "request",
            "response",
            "http",
            "rest",
            "graphql",
            "database",
            "db",
            "sql",
            "nosql",
            "orm",
            "query",
            "migration",
            "cache",
            "redis",
            "memcached",
            "session",
            "token",
            "jwt",
            "security",
            "encryption",
            "hashing",
            "validation",
            "sanitization",
            "error",
            "exception",
            "logging",
            "debugging",
            "monitoring",
            "deployment",
            "ci",
            "cd",
            "pipeline",
            "workflow",
            "build",
            "test",
            "unit",
            "integration",
            "e2e",
            "mock",
            "stub",
            "performance",
            "optimization",
            "benchmark",
            "load",
            "stress",
            "scalability",
            "high availability",
            "fault tolerance",
            "recovery",
        ]

        self.entrypoint_files = [
            "main.py",
            "app.py",
            "server.py",
            "index.py",
            "__init__.py",
            "api.py",
            "server.js",
            "app.js",
            "index.js",
            "main.js",
            "package.json",
            "requirements.txt",
            "setup.py",
            "Dockerfile",
        ]

    def clone_repo(self, repo_url: str) -> Tuple[str, str]:
        """Git 저장소 클론 및 기본 정보 추출"""
        repo_name = repo_url.split("/")[-1].replace(".git", "")
        target_dir = f"./temp_repo_{repo_name}_{int(time.time())}"

        try:
            from git import Repo

            if os.path.exists(target_dir):
                shutil.rmtree(target_dir)

            print(f"🔄 Cloning {repo_url}...")
            Repo.clone_from(repo_url, target_dir)
            return target_dir, repo_name
        except Exception as e:
            print(f"❌ Clone failed: {e}")
            return "", ""

    def analyze_code_structure(self, repo_dir: str) -> List[ast.AST]:
        """코드 구조 분석"""
        ast_nodes = []

        for root, dirs, files in os.walk(repo_dir):
            # 무시할 디렉토리 제외
            dirs[:] = [
                d
                for d in dirs
                if d
                not in {
                    ".git",
                    "node_modules",
                    "venv",
                    "__pycache__",
                    "dist",
                    "build",
                    "docs",
                    "test",
                    "tests",
                }
            ]

            for file in files:
                # 무시할 파일 확장자 제외
                if file.endswith(
                    (
                        ".py",
                        ".js",
                        ".ts",
                        ".jsx",
                        ".tsx",
                        ".java",
                        ".cpp",
                        ".c",
                        ".go",
                        ".rs",
                    )
                ):
                    file_path = os.path.join(root, file)
                    try:
                        with open(
                            file_path, "r", encoding="utf-8", errors="ignore"
                        ) as f:
                            content = f.read()
                            if content.strip():
                                try:
                                    tree = ast.parse(content)
                                    ast_nodes.append(
                                        {
                                            "tree": tree,
                                            "file_path": file_path,
                                            "file_name": file,
                                            "content": content,
                                        }
                                    )
                                except SyntaxError:
                                    continue
                    except Exception as e:
                        print(f"⚠️  Error reading {file_path}: {e}")
                        continue

        return ast_nodes

    def extract_imports(self, node: ast.AST) -> Set[str]:
        """Import 문 추출"""
        imports = set()

        for n in ast.walk(node):
            if isinstance(n, ast.Import):
                for alias in n.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(n, ast.ImportFrom):
                if n.module:
                    imports.add(n.module.split(".")[0])

        return imports

    def extract_function_calls(self, node: ast.AST) -> Set[str]:
        """함수 호출 추출"""
        calls = set()

        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                if hasattr(n.func, "id"):
                    calls.add(n.func.id)
                elif hasattr(n.func, "attr"):
                    calls.add(n.func.attr)

        return calls

    def calculate_importance_score(
        self, file_analysis: Dict, all_files: List[Dict]
    ) -> float:
        """중요도 점수 계산"""
        # 가중치 설정
        IMPORT_WEIGHT = 0.3
        CALL_WEIGHT = 0.25
        CENTRALITY_WEIGHT = 0.2
        BUSINESS_WEIGHT = 0.15
        ENTRYPOINT_WEIGHT = 0.1

        # Import 사용량
        import_count = len(file_analysis["imports"])
        import_score = min(import_count / 20, 1.0) * IMPORT_WEIGHT

        # 다른 함수 호출수
        call_count = len(file_analysis["called_functions"])
        call_score = min(call_count / 15, 1.0) * CALL_WEIGHT

        # 파일 중심성 (다른 파일에서 얼마나 참조되는가)
        ref_count = sum(
            1 for f in all_files if file_analysis["file_name"] in f["called_functions"]
        )
        centrality_score = min(ref_count / 10, 1.0) * CENTRALITY_WEIGHT

        # 비즈니스 키워드 관련성
        business_matches = len(
            set(file_analysis["business_keywords"]) & set(self.business_keywords)
        )
        business_score = min(business_matches / 10, 1.0) * BUSINESS_WEIGHT

        # Entrypoint 여부
        entrypoint_score = (
            1.0 if file_analysis["file_name"].lower() in self.entrypoint_files else 0.0
        )
        entrypoint_score *= ENTRYPOINT_WEIGHT

        # 최종 점수
        total_score = (
            import_score
            + call_score
            + centrality_score
            + business_score
            + entrypoint_score
        )
        return round(total_score, 2)

    def detect_orchestrator_functions(
        self, file_analysis: Dict, all_files: List[Dict]
    ) -> bool:
        """조율자 함수 탐지"""
        # 조율자 함수 조건:
        # 1. 여러 모듈 import
        # 2. 여러 함수 호출
        # 3. return 구조 복잡
        # 4. pipeline 역할

        if len(file_analysis["imports"]) < 3:
            return False

        if len(file_analysis["called_functions"]) < 3:
            return False

        # return 구조 복잡도 (간단한 버전)
        # 실제로는 AST 분석이 더 필요하지만 여기서는 단순화
        if "return" not in file_analysis["content"].lower():
            return False

        # pipeline 키워드 존재 여부
        pipeline_keywords = [
            "pipeline",
            "orchestrator",
            "manager",
            "controller",
            "coordinator",
        ]
        if any(
            keyword in file_analysis["content"].lower() for keyword in pipeline_keywords
        ):
            return True

        return False

    def analyze_function(
        self, node: ast.AST, file_path: str, content: str
    ) -> FunctionAnalysis:
        """단일 함수 분석"""
        # 함수 이름 추출
        if isinstance(node, ast.FunctionDef):
            func_name = node.name
        elif isinstance(node, ast.AsyncFunctionDef):
            func_name = node.name
        else:
            return None

        # docstring 추출
        docstring = ast.get_docstring(node) or ""

        # 파라미터 추출
        parameters = [arg.arg for arg in node.args.args]

        # return type 추출 (간단한 버전)
        return_type = ""
        if node.returns:
            if isinstance(node.returns, ast.Name):
                return_type = node.returns.id
            elif isinstance(node.returns, ast.Attribute):
                return_type = node.returns.attr

        # imports 추출
        imports = self.extract_imports(node)

        # 함수 호출 추출
        called_functions = self.extract_function_calls(node)

        # 비즈니스 키워드 탐지
        business_keywords = [
            kw for kw in self.business_keywords if kw in content.lower()
        ]

        # 복잡도 계산 (간단한 버전)
        complexity = len(node.body) + len(imports) + len(called_functions)

        return FunctionAnalysis(
            name=func_name,
            docstring=docstring,
            parameters=parameters,
            return_type=return_type,
            imports=list(imports),
            called_functions=list(called_functions),
            complexity=complexity,
            business_keywords=business_keywords,
            importance_score=0.0,  # 나중에 계산
            is_orchestrator=False,  # 나중에 계산
            file_path=file_path,
        )

    def analyze_repository(
        self, repo_url: str, company: str
    ) -> RepositoryAnalysisResult:
        """저장소 전체 분석"""
        # 저장소 클론
        repo_dir, repo_name = self.clone_repo(repo_url)
        if not repo_dir:
            return None

        # 코드 구조 분석
        ast_nodes = self.analyze_code_structure(repo_dir)

        # 파일별 분석 결과
        file_analyses = []
        all_function_analyses = []

        for node_data in ast_nodes:
            # 함수 분석
            function_analyses = []
            for node in ast.walk(node_data["tree"]):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    func_analysis = self.analyze_function(
                        node, node_data["file_path"], node_data["content"]
                    )
                    if func_analysis:
                        function_analyses.append(func_analysis)
                        all_function_analyses.append(func_analysis)

            # 파일 분석
            if function_analyses:
                # imports 집계
                all_imports = set()
                all_calls = set()
                for func in function_analyses:
                    all_imports.update(func.imports)
                    all_calls.update(func.called_functions)

                file_analysis = {
                    "file_name": node_data["file_name"],
                    "file_path": node_data["file_path"],
                    "content": node_data["content"],
                    "imports": list(all_imports),
                    "called_functions": list(all_calls),
                    "business_keywords": [],  # 나중에 채움
                    "function_analyses": function_analyses,
                }

                file_analyses.append(file_analysis)

        # 중요도 점수 계산
        for file_analysis in file_analyses:
            # 비즈니스 키워드 탐지
            business_keywords = []
            for func in file_analysis["function_analyses"]:
                business_keywords.extend(func.business_keywords)
            file_analysis["business_keywords"] = list(set(business_keywords))

            # 중요도 점수 계산
            file_analysis["importance_score"] = self.calculate_importance_score(
                file_analysis, file_analyses
            )

            # 조율자 함수 탐지
            file_analysis["is_orchestrator"] = self.detect_orchestrator_functions(
                file_analysis, file_analyses
            )

        # 기술 스택 추출
        all_imports = set()
        for file_analysis in file_analyses:
            all_imports.update(file_analysis["imports"])

        # 언어 및 프레임워크 추출
        main_language = "Python"  # 현재는 Python만 지원
        framework = []
        key_libraries = list(all_imports)

        # 아키텍처 패턴 추출 (간단한 버전)
        architecture_pattern = []
        if any("django" in lib.lower() for lib in key_libraries):
            architecture_pattern.append("MVC")
        elif any("flask" in lib.lower() for lib in key_libraries):
            architecture_pattern.append("MVC")
        elif any("fastapi" in lib.lower() for lib in key_libraries):
            architecture_pattern.append("Async API")

        # 핵심 모듈 추출
        core_modules = [
            fa.name for fa in all_function_analyses if fa.importance_score > 0.5
        ]

        # 조율자 함수 추출
        orchestrator_functions = [
            fa.name for fa in all_function_analyses if fa.is_orchestrator
        ]

        # 의존성 깊이 (간단한 버전)
        dependency_depth = [str(len(fa.imports)) for fa in all_function_analyses]

        # 코드 복잡도
        total_complexity = sum(fa.complexity for fa in all_function_analyses)
        code_complexity = "medium" if total_complexity < 100 else "high"

        # 테스트 존재 여부
        test_presence = any("test" in file.lower() for file in os.listdir(repo_dir))

        # 최종 결과
        result = RepositoryAnalysisResult(
            company=company,
            repo=repo_name,
            main_language=main_language,
            framework=framework,
            architecture_pattern=architecture_pattern,
            key_libraries=key_libraries,
            core_modules=core_modules,
            orchestrator_functions=orchestrator_functions,
            dependency_depth=dependency_depth,
            code_complexity=code_complexity,
            test_presence=test_presence,
            function_analyses=all_function_analyses,
            source_url=repo_url,
            analysis_date=datetime.now().isoformat(),
        )

        # 임시 디렉토리 정리
        shutil.rmtree(repo_dir)

        return result

    def save_analysis_result(
        self,
        result: RepositoryAnalysisResult,
        output_dir: str = "./intermediate_outputs",
    ) -> str:
        """분석 결과 JSON으로 저장"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / f"{result.company}_github_{result.repo}.json"

        result_data = asdict(result)
        result_data["function_analyses"] = [
            asdict(fa) for fa in result.function_analyses
        ]

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)

        print(f"📄 Saved GitHub analysis to {output_path}")
        return str(output_path)


def main():
    """테스트용 메인 함수"""
    # 테스트용 깃헙 저장소 (실제 저장소로 변경 필요)
    test_repo = "https://github.com/example/example-repo.git"
    test_company = "Test Company"

    analyzer = GitHubEnhancedAnalyzer(upstage_api_key="your_api_key")
    result = analyzer.analyze_repository(test_repo, test_company)

    if result:
        print(f"\n📊 Analysis Results:")
        print(f"Company: {result.company}")
        print(f"Repo: {result.repo}")
        print(f"Main Language: {result.main_language}")
        print(f"Core Modules: {', '.join(result.core_modules)}")
        print(f"Orchestrator Functions: {', '.join(result.orchestrator_functions)}")
        print(f"Code Complexity: {result.code_complexity}")

        # 중요 함수 출력
        important_funcs = [
            fa for fa in result.function_analyses if fa.importance_score > 0.5
        ]
        print(f"\n🔥 Important Functions ({len(important_funcs)}):")
        for func in important_funcs[:5]:  # 상위 5개만 출력
            print(f"  - {func.name} (Score: {func.importance_score})")
            print(f"    Business Keywords: {', '.join(func.business_keywords)}")
            print(f"    Parameters: {', '.join(func.parameters)}")

        # 결과 저장
        analyzer.save_analysis_result(result)


if __name__ == "__main__":
    main()
