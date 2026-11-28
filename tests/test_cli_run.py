from harness_py.cli import build_parser, main


def test_run_parser_accepts_task_and_persistence_options():
    args = build_parser().parse_args(
        ["run", "inspect repo", "--cwd", "/tmp", "--events", "events.jsonl"]
    )
    assert args.task == "inspect repo"
    assert args.cwd == "/tmp"
    assert args.events == "events.jsonl"


def test_config_still_redacts_api_key(monkeypatch, capsys):
    monkeypatch.setenv("HARNESS_API_KEY", "secret-value")
    assert main(["config"]) == 0
    output = capsys.readouterr().out
    assert "secret-value" not in output
    assert '"apiKeyConfigured": true' in output
