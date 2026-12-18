from argparse import ArgumentParser
from getpass import getpass
from pathlib import Path

from vault.files import process


def _new_password() -> str:
    password = getpass("New password: ")
    if password != getpass("Confirm password: "):
        raise ValueError("Passwords do not match")
    return password


def main() -> None:
    parser = ArgumentParser(prog="vault")
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("encrypt", "decrypt", "passwd"):
        command = commands.add_parser(action)
        command.add_argument("source", type=Path)
        if action != "passwd":
            command.add_argument("target", type=Path)

    parser.set_defaults(target=None)
    args = parser.parse_args()
    try:
        password = (
            _new_password()
            if args.action == "encrypt"
            else getpass("Password: ")
        )
        new = _new_password() if args.action == "passwd" else ""
        process(args.action, args.source, args.target, password, new)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
