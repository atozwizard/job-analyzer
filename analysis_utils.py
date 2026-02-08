import os
import ast
import shutil
import pathlib
import time
from typing import List, Dict, Tuple
from langchain_upstage import UpstageEmbeddings
from sklearn.metrics.pairwise import cosine_similarity

class CodeAnalyzer:
    def __init__(self, upstage_api_key: str):
        self.embeddings = UpstageEmbeddings(api_key=upstage_api_key, model="solar-embedding-1-large")
        
    def clone_repo(self, repo_url: str) -> str:
        """Git Clone and return directory path"""
        repo_name = repo_url.split('/')[-1].replace(".git", "")
        target_dir = f"./temp_repo_{repo_name}_{int(time.time())}"
        
        try:
            from git import Repo
            if os.path.exists(target_dir):
                shutil.rmtree(target_dir)
            
            print(f"⬇️ Cloning {repo_url}...")
            Repo.clone_from(repo_url, target_dir)
            return target_dir
        except Exception as e:
            print(f"❌ Clone failed: {e}")
            return ""

    def parse_code_structure(self, repo_dir: str) -> Tuple[str, List[Dict], int, List[str]]:
        """
        Parses the repository to extract:
        1. Structure Summary (Tree + Signatures) -> For LLM Context (Token Saving)
        2. AST Items (Function Bodies) -> For Embedding/Vector Search
        3. File Count
        4. Tech Keywords
        """
        structure_lines = []
        ast_items = [] # {name, doc, code, file, type}
        file_count = 0
        tech_set = set()
        
        ignore_dirs = {".git", "node_modules", "venv", "__pycache__", "dist", "build", "docs", "test", "tests"}
        ignore_exts = {".png", ".jpg", ".lock", ".pyc", ".class", ".pdf", ".exe", ".svg", ".json", ".xml", ".css", ".html"}
        
        # Tech Stack Mapping
        std_libs = {
            "os", "sys", "re", "json", "math", "random", "time", "datetime", "pathlib", "shutil", "typing", 
            "collections", "itertools", "functools", "logging", "asyncio", "threading", "subprocess", "abc"
        }
        lib_mapping = {"sklearn": "Scikit-Learn", "cv2": "OpenCV", "bs4": "BeautifulSoup", "dj": "Django", "tf": "TensorFlow", "np": "Numpy", "pd": "Pandas", "plt": "Matplotlib"}

        for path in pathlib.Path(repo_dir).rglob("*"):
            if path.is_dir() or any(p in ignore_dirs for p in path.parts) or path.suffix in ignore_exts:
                continue
            
            try:
                rel_path = path.relative_to(repo_dir)
                file_count += 1
                
                # 1. Tech Stack Detection
                if path.suffix == ".py": tech_set.add("Python")
                elif path.suffix == ".js": tech_set.add("JavaScript")
                elif path.suffix == ".ts": tech_set.add("TypeScript")
                elif path.suffix == ".java": tech_set.add("Java")
                
                content = path.read_text(encoding='utf-8', errors='ignore')
                
                # 2. AST Parsing (Python only for now)
                if path.suffix == ".py":
                    try:
                        tree = ast.parse(content)
                        structure_lines.append(f"\n📄 {rel_path}")
                        
                        for node in ast.walk(tree):
                            # Tech Keywords from Imports
                            if isinstance(node, ast.Import):
                                for n in node.names:
                                    mod = n.name.split('.')[0]
                                    if mod not in std_libs and not mod.startswith("_"):
                                        tech_set.add(lib_mapping.get(mod, mod.capitalize()))
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    mod = node.module.split('.')[0]
                                    if mod not in std_libs and not mod.startswith("_"):
                                        tech_set.add(lib_mapping.get(mod, mod.capitalize()))
                            
                            # Structure Extraction (Class/Func)
                            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                                if node.name.startswith("_"): continue # Skip private
                                
                                doc = ast.get_docstring(node) or ""
                                item_type = "Class" if isinstance(node, ast.ClassDef) else "Func"
                                
                                # Add to structure summary (Signature only)
                                structure_lines.append(f"  - [{item_type}] {node.name}: {doc.splitlines()[0] if doc else 'No doc'}")
                                
                                # Add to embedding candidates (Full Code)
                                code_segment = ast.get_source_segment(content, node)
                                if code_segment:
                                    ast_items.append({
                                        "name": node.name,
                                        "doc": doc,
                                        "code": code_segment,
                                        "file": str(rel_path),
                                        "type": item_type
                                    })
                                    
                    except SyntaxError:
                        structure_lines.append(f"  (Syntax Error in parsing {rel_path})")
                
                else:
                    # Non-Python files: Just list them
                    structure_lines.append(f"📄 {rel_path} (Non-Python)")
                    
            except Exception:
                pass
                
        return "\n".join(structure_lines), ast_items, file_count, list(tech_set)

    def get_relevant_code_bodies(self, ast_items: List[Dict], context: str, top_k: int = 5) -> str:
        """
        Uses Semantic Search to find code bodies relevant to the context (Company Biz/Values).
        Returns formatted string of the code bodies.
        """
        if not ast_items or not context:
            return ""
            
        print("🧠 [Solar Embedding] Calculating Code-Biz relevance...")
        
        # Candidate selection (simple filter first to save api calls)
        candidates = [item for item in ast_items if len(item['code']) < 2000] # Skip too huge blocks
        if not candidates: return ""
        
        # Prepare text for embedding: "FunctionName: DocString"
        candidate_texts = [f"{item['name']}: {item['doc']}" for item in candidates]
        
        try:
            # Embed Documents and Query
            doc_vectors = self.embeddings.embed_documents(candidate_texts)
            query_vector = self.embeddings.embed_query(context)
            
            # Calculate Similarity
            scores = cosine_similarity([query_vector], doc_vectors)[0]
            
            # Get Top-K
            top_indices = scores.argsort()[-top_k:][::-1]
            
            result_lines = []
            for idx in top_indices:
                score = scores[idx]
                item = candidates[idx]
                if score < 0.25: continue # Threshold
                
                result_lines.append(f"--- [Relevant Code] {item['file']} : {item['name']} (Score: {score:.2f}) ---")
                result_lines.append(item['code'])
                result_lines.append("--------------------------------------------------\n")
                
            return "\n".join(result_lines)
            
        except Exception as e:
            print(f"⚠️ Embedding failed: {e}")
            return ""

    def cleanup(self, path: str):
        if os.path.exists(path):
            try:
                shutil.rmtree(path)
            except: pass
