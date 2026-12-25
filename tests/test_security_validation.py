"""Validation tests for the auth helpers."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.security import decode_token, hash_password, verify_password


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        hash_password("")
    with pytest.raises(ValueError):
        hash_password(None)


def test_verify_password_rejects_bad_types():
    stored = hash_password("secret123")
    assert not verify_password(None, stored)
    assert not verify_password("secret123", None)
    assert not verify_password("secret123", "")


def test_decode_token_rejects_bad_input():
    assert decode_token("") is None
    assert decode_token(None) is None
    assert decode_token("a.b.c") is None
