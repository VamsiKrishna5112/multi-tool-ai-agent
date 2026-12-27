from agent import calculator, run_agent, summarise, word_count
def test_calculator(): assert calculator("15 * 8 + 20") == "140"
def test_word_count(): assert word_count("hello brave new world") == "4"
def test_summarise(): assert "First point" in summarise("First point. More detail.\nSecond point. Extra.")
def test_agent_loop():
    r = run_agent("calculate 6 * 7")
    assert r["answer"] == "42" and r["trace"][0]["tool"] == "calculator"
