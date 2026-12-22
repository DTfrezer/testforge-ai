from pathlib import Path
from app.analyzer import analyze_python, retrieve_context
def test_analyzer_finds_function(tmp_path:Path):
    (tmp_path/"sample.py").write_text("def calculate_total(items):\n    return sum(items)\n",encoding="utf-8")
    chunks=analyze_python(tmp_path)
    assert chunks and chunks[0]["name"]=="calculate_total"
def test_retrieval_ranks_matching_symbol():
    chunks=[{"name":"login_user","file":"auth.py","code":"def login_user(): pass"},{"name":"add_item","file":"cart.py","code":"def add_item(): pass"}]
    assert retrieve_context(chunks,"login user")[0]["name"]=="login_user"
