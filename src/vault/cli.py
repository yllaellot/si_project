from argparse import ArgumentParser
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.exceptions import InvalidTag

from vault import change_password, decrypt, encrypt


def _new_password() -> str:
    password = getpass("Новый пароль: ")
    if password != getpass("Повторите пароль: "):
        raise ValueError("Пароли не совпадают")
    return password


def main() -> None:
    parser = ArgumentParser(prog="vault")
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("encrypt", "decrypt", "passwd"):
        command = commands.add_parser(action)
        command.add_argument("source", type=Path)
        if action != "passwd":
            command.add_argument("target", type=Path)

    args = parser.parse_args()
    try:
        data = args.source.read_bytes()
        if args.action == "encrypt":
            result = encrypt(data, _new_password())
        elif args.action == "decrypt":
            result = decrypt(data, getpass("Пароль: "))
        else:
            old = getpass("Текущий пароль: ")
            result = change_password(data, old, _new_password())

        target = args.source if args.action == "passwd" else args.target
        with TemporaryDirectory(dir=target.parent) as directory:
            tmp = Path(directory) / "output"
            tmp.touch(mode=0o600)
            tmp.write_bytes(result)
            if args.action == "passwd":
                tmp.replace(target)
            else:
                target.hardlink_to(tmp)
    except InvalidTag:
        parser.error("Неверный пароль или файл повреждён")
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
