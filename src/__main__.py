"""Командная строка учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from .assembly import parse_assembly
from .isa import describe_fields


def add_assembler(commands):
    """Задать пути и флаги ассемблера."""
    parser = commands.add_parser("assemble", help="собрать YAML-программу")
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="входной YAML")
    parser.add_argument("-o", "--output", type=Path, required=True,
                        help="выходной бинарный файл")
    parser.add_argument("-t", "--test", action="store_true",
                        help="напечатать поля команд")
    parser.set_defaults(action=assemble)


def assemble(args):
    """Прочитать программу и при тестировании показать её поля."""
    instructions = parse_assembly(args.input.read_text(encoding="utf-8-sig"))
    if args.test:
        for instruction in instructions:
            print(describe_fields(instruction))


def main(argv=None):
    """Выполнить команду и сообщить об ошибке через stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add_assembler(commands)
    args = parser.parse_args(argv)
    try:
        args.action(args)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
