import pytest
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token


class TestPasswordHashing:
    def test_hash_is_string(self):
        assert isinstance(hash_password("secret"), str)

    def test_verify_correct(self):
        h = hash_password("mypassword")
        assert verify_password("mypassword", h) is True

    def test_verify_wrong(self):
        h = hash_password("mypassword")
        assert verify_password("wrong", h) is False

    def test_hashes_differ(self):
        assert hash_password("x") != hash_password("x")


class TestJWT:
    def test_encode_decode(self):
        token = create_access_token({"sub": "42", "username": "bob"})
        payload = decode_access_token(token)
        assert payload["sub"] == "42"
        assert payload["username"] == "bob"

    def test_invalid_token_returns_none(self):
        assert decode_access_token("bad.token.here") is None

    def test_tampered_token_returns_none(self):
        token = create_access_token({"sub": "1"})
        assert decode_access_token(token + "x") is None
