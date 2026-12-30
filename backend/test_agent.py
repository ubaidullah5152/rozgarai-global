import json
from rozgarai import agent

def test_agent_runs_tool_then_answers(monkeypatch):
    replies = iter([
        {"role": "assistant", "tool_calls": [{"id": "1", "function": {
            "name": "update_profile", "arguments": json.dumps({"add_skills": ["SQL", "sql"]})}}]},
        {"role": "assistant", "content": "Done"},
    ])
    monkeypatch.setattr(agent, "chat", lambda *a: next(replies))
    monkeypatch.setattr(agent, "save_data", lambda db: None)
    db = {"profile": {}}
    assert agent.run_agent([{"role": "user", "content": "add sql"}], db, "p", "k", "m") == ("Done", ["update_profile"])
    assert db["profile"]["skills"] == ["SQL"]

def test_unknown_job_is_rejected():
    assert "error" in agent.run_tool("save_job", {"job_id": "x"}, {"jobs": []})
