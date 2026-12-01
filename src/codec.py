"""Упаковка и чтение полей машинной команды."""

from .isa import OPCODE_BITS, OPERATIONS, Instruction


OPCODE_MASK = (1 << OPCODE_BITS) - 1
OPCODE_NAMES = {spec.opcode: name for name, spec in OPERATIONS.items()}


def encode_instruction(instruction):
    """Записать код операции и операнды от младших битов к старшим."""
    spec = OPERATIONS[instruction.operation]
    word = spec.opcode
    shift = OPCODE_BITS
    for operand, (_, width) in zip(instruction.operands, spec.fields):
        word |= operand << shift
        shift += width
    return word.to_bytes(spec.size, "little")


def decode_instruction(program, offset):
    """Вернуть команду и смещение следующей команды в потоке байтов."""
    opcode = program[offset] & OPCODE_MASK
    if opcode not in OPCODE_NAMES:
        raise ValueError(f"Байт {offset}: неизвестный код операции {opcode}")
    name = OPCODE_NAMES[opcode]
    spec = OPERATIONS[name]
    end = offset + spec.size
    if end > len(program):
        raise ValueError(f"Байт {offset}: неполная команда {name}")
    word = int.from_bytes(program[offset:end], "little") >> OPCODE_BITS
    values = []
    for _, width in spec.fields:
        values.append(word & ((1 << width) - 1))
        word >>= width
    if word:
        raise ValueError(f"Байт {offset}: ненулевые резервные биты")
    return Instruction(name, tuple(values)), end
