"""Day 1 冒烟测试:CLI 与配置加载。"""

from harness_py.cli import BANNER, load_provider_config, main


def test_hello_command(capsys):
    exit_code = main(["hello"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert BANNER in captured.out
    assert "hello from harness-py" in captured.out


def test_unknown_command_exits_nonzero(capsys):
    exit_code = main(["nope"])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "unknown command" in captured.err


def test_config_masks_missing_api_key(capsys):
    assert main(["config"]) == 0
    out = capsys.readouterr().out
    assert '"apiKeyConfigured": false' in out


def test_load_provider_config_reads_env():
    cfg = load_provider_config(
        {
            "HARNESS_BASE_URL": "https://example.test/v1",
            "HARNESS_API_KEY": "sk-test",
            "HARNESS_MODEL": "test-model",
        }
    )
    assert cfg.base_url == "https://example.test/v1"
    assert cfg.api_key == "sk-test"
    assert cfg.model == "test-model"
