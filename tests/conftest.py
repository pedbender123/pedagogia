import pytest

from pedagogia import memoria


@pytest.fixture(autouse=True)
def banco(tmp_path, monkeypatch):
    monkeypatch.setenv("PEDAGOGIA_DB", str(tmp_path / "memoria.db"))
    memoria._iniciados.clear()
    yield