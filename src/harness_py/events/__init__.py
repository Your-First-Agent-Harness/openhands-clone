"""事件模型包(D2):Event 基类、来源枚举与 JSON codec。"""

from .model import Event, EventSource, utc_now

__all__ = ["Event", "EventSource", "utc_now"]
