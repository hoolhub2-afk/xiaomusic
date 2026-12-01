"""断言型冒烟测试：只覆盖不依赖网络、Node 和小米账号的核心路径。"""

import json
import socket
import subprocess
import sys
from pathlib import Path

from xiaomusic.config_manager import ConfigManager
from xiaomusic.utils.network_utils import is_safe_outbound_url
from xiaomusic.utils.text_utils import keyword_detection


class _FakeConfig:
    def __init__(self, filename):
        self.filename = str(filename)

    def getsettingfile(self):
        return self.filename


class _FakeLog:
    def info(self, _msg):
        pass


def test_config_manager_writes_valid_json_atomically(tmp_path):
    filename = tmp_path / "setting.json"
    payload = {"demo": "值", "nested": {"a": [1, 2, 3]}}

    ConfigManager(_FakeConfig(filename), _FakeLog()).do_saveconfig(payload)

    with filename.open(encoding="utf-8") as f:
        assert json.load(f) == payload
    assert not (tmp_path / "setting.json.tmp").exists()


def test_outbound_url_guard_rejects_private_addresses(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda _host, _port: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 0))
        ],
    )

    assert is_safe_outbound_url("http://example.com") is False
    assert is_safe_outbound_url("file:///etc/passwd") is False
    assert (
        is_safe_outbound_url("http://example.com", allowed_netlocs={"example.com"})
        is True
    )


def test_outbound_url_guard_allows_public_address(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda _host, _port: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("1.1.1.1", 0))
        ],
    )

    assert is_safe_outbound_url("https://example.com") is True


def test_keyword_detection_orders_by_similarity():
    candidates = ["八年的爱新版", "八年的爱", "其他"]

    matches, remains = keyword_detection("八年的爱", candidates, n=2)

    assert matches == ["八年的爱", "八年的爱新版"]
    assert "其他" in remains


def test_cli_help_smoke():
    cli_path = Path(__file__).resolve().parents[1] / "xiaomusic.py"

    result = subprocess.run(
        [sys.executable, str(cli_path), "-h"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "usage" in (result.stdout + result.stderr).lower()
