"""Unit tests for password hashing and access tokens."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_round_trip():
    stored = hash_password("correct horse battery staple")
    assert verify_password("correct horse battery staple", stored)
    assert not verify_password("wrong password", stored)


def test_same_password_hashes_differently():
    # Random salt per hash, so stored values must not match.
    assert hash_password("secret123") != hash_password("secret123")


def test_malformed_stored_hash_is_rejected():
    assert not verify_password("secret123", "not-a-valid-hash")


def test_access_token_round_trip():
    token = create_access_token(7)
    assert decode_token(token) == 7
    assert decode_token(token + "tampered") is None
    assert decode_token("not-a-token") is None
