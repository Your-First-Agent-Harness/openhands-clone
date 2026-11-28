import subprocess

from harness_py.prompt import build_system_prompt


def test_prompt_includes_workspace_rules_and_git_context(tmp_path):
    (tmp_path / "AGENTS.md").write_text("Always test changes.\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    prompt = build_system_prompt(tmp_path)
    assert "Always test changes." in prompt
    assert f"workspace: {tmp_path}" in prompt
    assert "git branch:" in prompt
    assert "available actions:" in prompt


def test_prompt_is_deterministic_without_git_or_rules(tmp_path):
    assert build_system_prompt(tmp_path) == build_system_prompt(tmp_path)
