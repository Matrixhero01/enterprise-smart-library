import pytest


@pytest.fixture(autouse=True)
def set_test_secret_key(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-ci-only")
