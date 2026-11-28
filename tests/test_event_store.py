from pathlib import Path

import pytest

from harness_py.events import CmdRunAction, EventStoreError, JsonlEventStore


def test_jsonl_store_appends_and_reads_offsets(tmp_path: Path):
    store = JsonlEventStore(tmp_path / "events.jsonl")
    first = CmdRunAction.create("pwd")
    second = CmdRunAction.create("ls")
    assert store.append(first) == 0
    assert store.append(second) == 1
    assert store.count() == 2
    assert [event for _, event in store.read()] == [first, second]
    assert list(store.read(start=1)) == [(1, second)]


def test_store_creates_parent_and_empty_read_is_safe(tmp_path: Path):
    store = JsonlEventStore(tmp_path / "nested" / "events.jsonl")
    assert list(store.read()) == []
    assert store.count() == 0
    assert store.path.parent.exists()


def test_negative_offset_and_corrupt_line_are_rejected(tmp_path: Path):
    store = JsonlEventStore(tmp_path / "events.jsonl")
    with pytest.raises(EventStoreError, match="non-negative"):
        list(store.read(start=-1))
    store.path.write_text('{"broken": true}\n', encoding="utf-8")
    with pytest.raises(EventStoreError, match="offset 0"):
        list(store.read())


def test_trailing_partial_record_can_be_recovered(tmp_path: Path):
    store = JsonlEventStore(tmp_path / "events.jsonl")
    store.append(CmdRunAction.create("echo ok"))
    with store.path.open("ab") as stream:
        stream.write(b'{"partial":')
    assert store.recover_trailing_partial() is True
    assert store.count() == 1
    assert store.recover_trailing_partial() is False
