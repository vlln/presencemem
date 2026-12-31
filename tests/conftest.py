"""Pytest configuration: live LLM tests are opt-in.

The three end-to-end tests in ``test_minimal.py`` call a real OpenAI-compatible
gateway (default model ``devin/swe-2-1``, roughly 10-30s per consolidation).
They are skipped unless ``MP_RUN_LIVE=1`` is set, so a fresh clone can run the
offline suite without credentials or a local gateway.
"""

from __future__ import annotations

import os

import pytest


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "live: tests calling a real LLM gateway; enable with MP_RUN_LIVE=1",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    if os.environ.get("MP_RUN_LIVE") == "1":
        return
    skip_live = pytest.mark.skip(
        reason="live LLM test; set MP_RUN_LIVE=1 with a reachable gateway to run"
    )
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip_live)
