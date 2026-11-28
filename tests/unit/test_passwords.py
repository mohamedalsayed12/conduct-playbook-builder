"""Unit tests for argon2 password verification."""

from __future__ import annotations

import pytest

from app.security.passwords import hash_password, verify_password


def test_verify_password_accepts_matching_password() -> None:
    assert verify_password(hash_password("secure-password-1"), "secure-password-1")


def test_verify_password_rejects_wrong_password() -> None:
    assert not verify_password(hash_password("secure-password-1"), "other-password")


@pytest.mark.parametrize(
    "stored_hash",
    [
        "not-an-argon2-hash",
        "",
        "$argon2id$v=19$m=65536,t=3,p=4$corrupted",
        "$2b$12$abcdefghijklmnopqrstuuS7cN3P6I9nM2S3rxxkHrhgF5eYI0V4C",
    ],
)
def test_verify_password_returns_false_for_malformed_hash(stored_hash: str) -> None:
    assert not verify_password(stored_hash, "secure-password-1")
