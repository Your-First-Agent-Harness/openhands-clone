from harness_py.microagent import inject_instructions, load_microagents, matching_microagents


def test_microagent_loads_trigger_and_injects_instructions(tmp_path):
    directory = tmp_path / "microagents"
    directory.mkdir()
    (directory / "python.md").write_text(
        "trigger: python\n---\nUse type hints and run tests.\n", encoding="utf-8"
    )
    agents = load_microagents(directory)
    assert agents[0].name == "python"
    assert [agent.name for agent in matching_microagents("write Python code", agents)] == ["python"]
    assert "Use type hints" in inject_instructions("write Python code", agents)


def test_microagent_does_not_inject_when_trigger_absent(tmp_path):
    directory = tmp_path / "microagents"
    directory.mkdir()
    (directory / "docs.md").write_text("trigger: docs\n---\nDocument changes.\n", encoding="utf-8")
    agents = load_microagents(directory)
    assert inject_instructions("run tests", agents) == "run tests"
