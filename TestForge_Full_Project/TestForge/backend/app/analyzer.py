"""Lightweight Python source indexer used to build grounded RAG context."""
import ast
from pathlib import Path

IGNORED = {".venv", "venv", "node_modules", ".git", "__pycache__", "dist", "build"}
def analyze_python(root: Path, limit: int = 80) -> list[dict]:
    chunks=[]
    for path in root.rglob("*.py"):
        if any(part in IGNORED for part in path.parts): continue
        try: source=path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError): continue
        if len(source) > 100_000: continue
        try: tree=ast.parse(source)
        except SyntaxError: continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                start=node.lineno; end=getattr(node, "end_lineno", start)
                lines=source.splitlines()[start-1:end]
                chunks.append({"file":str(path.relative_to(root)),"name":node.name,"kind":type(node).__name__,"line":start,"code":"\n".join(lines)[:9000]})
                if len(chunks)>=limit: return chunks
    return chunks

def retrieve_context(chunks: list[dict], query: str, top_k: int=8) -> list[dict]:
    terms={t.lower() for t in query.replace("_"," ").split() if len(t)>2}
    def score(c):
        hay=(c["name"]+" "+c["file"]+" "+c["code"]).lower()
        return sum(2 if term in c["name"].lower() else 1 for term in terms if term in hay)
    return sorted(chunks,key=score,reverse=True)[:top_k]
