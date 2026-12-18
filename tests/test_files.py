from pathlib import Path
from zipfile import ZipFile

import pytest

from vault.files import process


def test_directory(tmp_path: Path) -> None:
    source = tmp_path / "source"
    (source / "пустая").mkdir(parents=True)
    (source / "a").write_bytes(b"hello")
    box = tmp_path / "box"
    output = tmp_path / "folder.zip"
    process("encrypt", source, box, "pw")
    process("decrypt", box, output, "pw")
    with ZipFile(output) as archive:
        assert archive.read("a") == b"hello"
        assert archive.getinfo("пустая/").is_dir()


def test_link_rejected(tmp_path: Path) -> None:
    (tmp_path / "link").symlink_to(tmp_path)
    with pytest.raises(ValueError):
        process("encrypt", tmp_path, tmp_path / "box", "pw")


def test_failed_update(tmp_path: Path) -> None:
    source = tmp_path / "src"
    source.write_bytes(b"hello")
    box = tmp_path / "box"
    process("encrypt", source, box, "pw")
    original = box.read_bytes()
    with pytest.raises(ValueError):
        process("passwd", box, None, "wrong", "new")
    assert box.read_bytes() == original
    damaged = original[:-1]
    box.write_bytes(damaged)
    with pytest.raises(ValueError):
        process("passwd", box, None, "pw", "new")
    assert box.read_bytes() == damaged
    with pytest.raises(ValueError):
        process("decrypt", box, tmp_path / "out", "pw")
    assert not (tmp_path / "out").exists()
