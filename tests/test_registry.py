import pytest

from harness_py.runtime import LocalRuntime, RuntimeRegistry


def test_registry_registers_and_creates_runtime():
    registry = RuntimeRegistry()
    registry.register(" local ", LocalRuntime)
    assert registry.names() == ("local",)
    assert isinstance(registry.create("LOCAL"), LocalRuntime)


def test_registry_rejects_duplicate_and_unknown():
    registry = RuntimeRegistry()
    registry.register("local", LocalRuntime)
    with pytest.raises(ValueError):
        registry.register("LOCAL", LocalRuntime)
    with pytest.raises(KeyError):
        registry.create("missing")
