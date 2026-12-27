"""Multi-tool AI agent: plans, calls tools, and answers with grounded results.

Uses Gemini when GEMINI_API_KEY is set; otherwise falls back to a
rule-based planner so the agent loop and tools can be demoed offline.
"""
import ast, json, operator, os, re, urllib.request

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}

def calculator(expr: str) -> str:
    """Safely evaluate an arithmetic expression."""
    def ev(node):
        if isinstance(node, ast.Expression): return ev(node.body)
        if isinstance(node, ast.Constant): return node.value
        if isinstance(node, ast.BinOp): return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp): return -ev(node.operand)
        raise ValueError("unsupported expression")
    return str(ev(ast.parse(expr, mode="eval")))

def word_count(text: str) -> str:
    return str(len(text.split()))

def summarise(text: str) -> str:
    """Extractive summary: first sentence of each paragraph."""
    parts = [p.strip().split(". ")[0] for p in text.split("\n") if p.strip()]
    return ". ".join(parts) + ("." if parts else "")

TOOLS = {"calculator": calculator, "word_count": word_count, "summarise": summarise}

def plan_offline(task: str):
    """Rule-based planner used when no LLM key is available."""
    m = re.search(r"[\d\.\s\+\-\*/\(\)%]{3,}", task)
    if any(w in task.lower() for w in ("calculate", "what is", "compute")) and m:
        return [("calculator", m.group(0).strip())]
    if "how many words" in task.lower():
        return [("word_count", task.split(":", 1)[-1])]
    if "summar" in task.lower():
        return [("summarise", task.split(":", 1)[-1])]
    return []

def plan_gemini(task: str, key: str):
    prompt = (f"Pick tools from {list(TOOLS)} for this task. Reply ONLY as JSON list "
              f'[{{"tool": name, "input": "..."}}]. Task: {task}')
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        text = json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
    return [(s["tool"], s["input"]) for s in json.loads(re.search(r"\[.*\]", text, re.S).group(0))]

def run_agent(task: str) -> dict:
    key = os.environ.get("GEMINI_API_KEY")
    steps = plan_gemini(task, key) if key else plan_offline(task)
    trace, results = [], []
    for tool, arg in steps:
        out = TOOLS[tool](arg)
        trace.append({"tool": tool, "input": arg, "output": out})
        results.append(out)
    answer = results[-1] if results else "No tool matched; try calculate / word count / summarise."
    return {"task": task, "trace": trace, "answer": answer}

if __name__ == "__main__":
    import sys
    print(json.dumps(run_agent(" ".join(sys.argv[1:]) or "calculate 15 * 8 + 20"), indent=2))
