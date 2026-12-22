"""LLM adapter. Works with OpenAI-compatible chat-completions APIs."""
import json
import httpx
from .config import settings

class AIUnavailable(RuntimeError): pass
def generate_tests(context: list[dict], instruction: str) -> str:
    if not settings.openai_api_key:
        # Deterministic offline starter so the app remains demonstrable without a key.
        target = context[0] if context else None
        if not target: return "# No Python functions/classes were found. Add source code and retry.\n"
        name=target["name"]
        module=target["file"].replace("\\", "/").removesuffix(".py").replace("/", ".")
        if module.endswith(".__init__"): module=module[:-9]
        return ("# Offline smoke-test scaffold. Review imports and add behavioral assertions.\n"
                "import importlib, sys\n"
                "sys.path.insert(0, '/repo')\n"
                f"module = importlib.import_module({module!r})\n"
                f"def test_{name}_is_available():\n    assert hasattr(module, {name!r})\n")
    payload={"model":settings.openai_model,"temperature":0.2,"messages":[
      {"role":"system","content":"You are a senior Python QA engineer. Generate pytest tests only. Use only behavior supported by supplied code. Do not invent imports or APIs. Include edge cases. Output valid Python source, no markdown fences."},
      {"role":"user","content":f"Task: {instruction}\nRelevant source context (JSON):\n{json.dumps(context, ensure_ascii=False)}\nWrite focused pytest tests. If behavior is unclear, test only what can be established from code."}] }
    try:
        r=httpx.post(settings.openai_base_url.rstrip("/")+"/chat/completions",headers={"Authorization":f"Bearer {settings.openai_api_key}"},json=payload,timeout=90)
        r.raise_for_status(); return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc: raise AIUnavailable(f"LLM request failed: {exc}") from exc
