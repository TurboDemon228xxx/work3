"""Командная строка учебной виртуальной машины."""

import argparse
import json
import sys
from pathlib import Path

from .assembly import parse_assembly
from .codec import encode_instruction
from .isa import describe_fields
from .machine import run_program


MIN_ADDRESS = 0


def add_assembler(commands):
    """Задать пути и флаги ассемблера."""
    parser = commands.add_parser("assemble", help="собрать YAML-программу")
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="входной YAML")
    parser.add_argument("-o", "--output", type=Path, required=True,
                        help="выходной бинарный файл")
    parser.add_argument("-t", "--test", action="store_true",
                        help="напечатать байты каждой команды")
    parser.add_argument("--fields", action="store_true",
                        help="показать промежуточные поля A–D")
    parser.set_defaults(action=assemble)


def assemble(args):
    """Собрать программу в бинарный файл и показать выбранные детали."""
    instructions = parse_assembly(args.input.read_text(encoding="utf-8-sig"))
    payloads = [encode_instruction(item) for item in instructions]
    program = b"".join(payloads)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(program)
    if args.fields:
        for instruction in instructions:
            print(describe_fields(instruction))
    if args.test:
        for data in payloads:
            print(", ".join(f"0x{byte:02X}" for byte in data))
    print(f"Размер двоичного файла: {len(program)} байт")


def parse_range(text):
    """Принять неотрицательные адреса в форме НАЧАЛО:КОНЕЦ."""
    try:
        start, end = map(int, text.split(":"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("нужен диапазон НАЧАЛО:КОНЕЦ") from exc
    if not MIN_ADDRESS <= start <= end:
        raise argparse.ArgumentTypeError("нужно 0 ≤ НАЧАЛО ≤ КОНЕЦ")
    return start, end


def add_runner(commands):
    """Задать пути и адреса дампа для интерпретатора."""
    parser = commands.add_parser("run", help="выполнить двоичную программу")
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="входной бинарный файл")
    parser.add_argument("-o", "--output", type=Path, required=True,
                        help="выходной JSON с дампом памяти")
    parser.add_argument("-r", "--range", type=parse_range, required=True,
                        help="диапазон адресов НАЧАЛО:КОНЕЦ включительно")
    parser.set_defaults(action=run)


def run(args):
    """Исполнить бинарную программу и записать выбранные ячейки памяти."""
    machine = run_program(args.input.read_bytes())
    report = json.dumps(machine.dump(*args.range), indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Дамп памяти: {args.output}")


def main(argv=None):
    """Выполнить команду и сообщить об ошибке через stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add_assembler(commands)
    add_runner(commands)
    args = parser.parse_args(argv)
    try:
        args.action(args)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
