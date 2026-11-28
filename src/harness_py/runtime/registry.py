"""Configurable runtime plugin registry(D24)."""

from __future__ import annotations

from collections.abc import Callable

from .base import Runtime

RuntimeFactory = Callable[[], Runtime]


class RuntimeRegistry:
    def __init__(self) -> None:
        self._factories: dict[str, RuntimeFactory] = {}

    def register(self, name: str, factory: RuntimeFactory) -> None:
        normalized = name.strip().casefold()
        if not normalized:
            raise ValueError("runtime name must not be empty")
        if normalized in self._factories:
            raise ValueError(f"runtime already registered: {normalized}")
        self._factories[normalized] = factory

    def create(self, name: str) -> Runtime:
        try:
            factory = self._factories[name.strip().casefold()]
        except KeyError as exc:
            raise KeyError(f"unknown runtime: {name}") from exc
        return factory()

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._factories))
