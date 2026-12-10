import pytest


@pytest.fixture(autouse=True)
def senha_rapida(settings):
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
