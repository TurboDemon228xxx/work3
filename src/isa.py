"""Таблица команд и промежуточное представление."""

from dataclasses import dataclass


OPCODE_BITS = 4
REGISTER_BITS = 5
REGISTER_COUNT = 1 << REGISTER_BITS


@dataclass(frozen=True)
class Operation:
    """Код, размер и последовательность полей после кода операции."""

    opcode: int
    size: int
    fields: tuple[tuple[str, int], ...]


OPERATIONS = {
    "load": Operation(14, 3, (("dst", REGISTER_BITS), ("value", 9))),
    "read": Operation(12, 2, (("dst", REGISTER_BITS), ("addr", REGISTER_BITS))),
    "write": Operation(0, 2, (("addr", REGISTER_BITS), ("src", REGISTER_BITS))),
    "or": Operation(6, 3, (
        ("base", REGISTER_BITS), ("offset", 6), ("dst", REGISTER_BITS),
    )),
}


@dataclass(frozen=True)
class Instruction:
    """Имя команды и операнды в порядке полей спецификации."""

    operation: str
    operands: tuple[int, ...]


def describe_fields(instruction):
    """Вывести поля A, B, C и при наличии D со значениями."""
    opcode = OPERATIONS[instruction.operation].opcode
    values = (opcode, *instruction.operands)
    return ", ".join(f"{key}={value}" for key, value in zip("ABCD", values))
