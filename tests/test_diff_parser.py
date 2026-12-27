import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.diff_parser import parse_diff

# A sample diff we can use across all tests
SAMPLE_DIFF = Path("sample_data/sample_diff.patch").read_text()


def test_files_changed():
    result = parse_diff(SAMPLE_DIFF)
    assert result["files_changed"] == ["auth/login.py"]


def test_added_lines():
    result = parse_diff(SAMPLE_DIFF)
    assert result["added_lines"] == 4


def test_removed_lines():
    result = parse_diff(SAMPLE_DIFF)
    assert result["removed_lines"] == 2


def test_risk_keywords_detected():
    result = parse_diff(SAMPLE_DIFF)
    assert "token" in result["risk_keywords"]
    assert "jwt" in result["risk_keywords"]
    assert "password" in result["risk_keywords"]


def test_empty_diff_returns_empty():
    result = parse_diff("")
    assert result["files_changed"] == []
    assert result["added_lines"] == 0
    assert result["removed_lines"] == 0
    assert result["risk_keywords"] == []
