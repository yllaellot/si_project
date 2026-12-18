"""File operations shared by the console and desktop interfaces."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from cryptography.exceptions import InvalidTag

from vault import change_password, decrypt, encrypt


def _pack(folder: Path) -> bytes:
    def fail(error: OSError) -> None:
        raise error

    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for root, dirs, files in folder.walk(on_error=fail):
            for name in dirs + files:
                path = root / name
                if path.is_symlink() or not (path.is_dir() or path.is_file()):
                    raise ValueError(f"Недопустимый элемент папки — {path}")
                archive.write(path, path.relative_to(folder))
    return buffer.getvalue()


def process(
    action: str,
    source: Path,
    target: Path | None,
    password: str,
    new_password: str = "",
) -> None:
    if source.is_symlink():
        raise ValueError("Укажите файл или папку напрямую, без ссылки")
    if action == "passwd":
        target = source
    elif target is None:
        raise ValueError("Укажите путь для результата")
    elif target.exists():
        raise FileExistsError(f"Файл уже существует — {target}")

    try:
        if action == "encrypt":
            data = _pack(source) if source.is_dir() else source.read_bytes()
            result = encrypt(data, password)
        elif action == "decrypt":
            result = decrypt(source.read_bytes(), password)
        elif action == "passwd":
            result = change_password(
                source.read_bytes(), password, new_password
            )
        else:
            raise ValueError("Неизвестная операция")
    except InvalidTag:
        raise ValueError("Неверный пароль или файл повреждён") from None

    with TemporaryDirectory(dir=target.parent) as directory:
        tmp = Path(directory) / "output"
        tmp.touch(mode=0o600)
        tmp.write_bytes(result)
        if action == "passwd":
            tmp.replace(target)
        else:
            target.hardlink_to(tmp)
