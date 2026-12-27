# Multi-Tool AI Agent

An AI agent that plans a task, selects tools, executes them, and returns a
grounded answer with a full step trace.

## How it works
1. **Plan** – Gemini (when `GEMINI_API_KEY` is set) picks tools and inputs as
   structured JSON; a rule-based planner is the offline fallback.
2. **Act** – tools run in sequence: safe calculator (AST-based, no `eval`),
   word counter, extractive summariser.
3. **Answer** – the final tool output is returned with the trace of every step,
   so each answer can be checked against the tool that produced it.

## Run
```bash
python agent.py "calculate 15 * 8 + 20"
GEMINI_API_KEY=your_key python agent.py "summarise: <long text>"
pytest -q
```

## Design choices
- Structured JSON tool plans instead of free text, so parsing never guesses.
- AST-whitelisted calculator: arithmetic only, no arbitrary code execution.
- Offline fallback keeps the agent loop demoable without an API key.
