"""Scrcpy Studio UI Package."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .app_window import AppWindow

__all__ = ["AppWindow"]


def __getattr__(name: str):
    if name == "AppWindow":
        from .app_window import AppWindow
        return AppWindow
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
