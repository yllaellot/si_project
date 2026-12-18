from pathlib import Path

import pytest
from cryptography.exceptions import InvalidTag

from vault import change_password, decrypt, encrypt
from vault.cli import main


@pytest.mark.parametrize("data", [b"", bytes(range(256))])
def test_round_trip(data: bytes) -> None:
    blob = encrypt(data, "pässword")
    assert blob != encrypt(data, "pässword")
    assert decrypt(blob, "pässword") == data


def test_password_change() -> None:
    data = b"secret"
    blob = encrypt(data, "old")
    updated = change_password(blob, "old", "new")
    assert updated[-len(data) - 16 :] == blob[-len(data) - 16 :]
    assert decrypt(updated, "new") == data
    with pytest.raises(InvalidTag):
        decrypt(updated, "old")


@pytest.mark.parametrize("index", [4, 35, -1])
def test_tampering(index: int) -> None:
    blob = bytearray(encrypt(b"secret", "pw"))
    blob[index] ^= 1
    with pytest.raises(InvalidTag):
        decrypt(bytes(blob), "pw")
    with pytest.raises(InvalidTag):
        change_password(bytes(blob), "pw", "new")


def test_invalid_input() -> None:
    with pytest.raises(ValueError):
        encrypt(b"secret", "")
    with pytest.raises(ValueError):
        decrypt(b"VLT1", "pw")


def test_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)

    def run(*args: str, passwords: list[str]) -> None:
        answers = iter(passwords)
        monkeypatch.setattr("vault.cli.getpass", lambda _: next(answers))
        monkeypatch.setattr("sys.argv", ["vault", *args])
        main()

    Path("in").write_bytes(b"secret")
    run("encrypt", "in", "box", passwords=["a", "a"])
    run("passwd", "box", passwords=["a", "b", "b"])
    with pytest.raises(SystemExit):
        run("decrypt", "box", "out", passwords=["a"])
    assert not Path("out").exists()
    run("decrypt", "box", "out", passwords=["b"])
    assert Path("out").read_bytes() == b"secret"
    with pytest.raises(SystemExit):
        run("encrypt", "in", "out", passwords=["a", "a"])
    assert Path("out").read_bytes() == b"secret"
