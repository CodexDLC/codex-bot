"""Feature discovery must keep optional stream dependencies optional."""

import subprocess
import sys

import pytest

pytestmark = pytest.mark.unit


def test_telegram_discovery_imports_without_codex_platform() -> None:
    script = """
import builtins
from types import SimpleNamespace

original_import = builtins.__import__

def without_platform(name, *args, **kwargs):
    if name == "codex_platform" or name.startswith("codex_platform."):
        raise ModuleNotFoundError("No module named 'codex_platform'")
    return original_import(name, *args, **kwargs)

builtins.__import__ = without_platform
from codex_bot.engine.discovery.service import FeatureDiscoveryService

service = FeatureDiscoveryService(installed_features=["profile"])
service._load_module = lambda name, feature_type: SimpleNamespace()
service.discover_all()
assert service.collect_aiogram_routers() == []
"""
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_redis_discovery_still_registers_stream_router() -> None:
    script = """
from types import SimpleNamespace
from unittest.mock import Mock, patch

from codex_platform.streams import StreamRouter
from codex_bot.engine.discovery.service import FeatureDiscoveryService

router = StreamRouter()
dispatcher = Mock()
service = FeatureDiscoveryService(installed_redis_features=["updates"], redis_dispatcher=dispatcher)

with (
    patch.object(service, "_load_module", return_value=SimpleNamespace()),
    patch(
        "codex_bot.engine.discovery.service.importlib.import_module",
        return_value=SimpleNamespace(redis_router=router),
    ),
):
    service.discover_all()

dispatcher.include_router.assert_called_once_with(router)
"""
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
