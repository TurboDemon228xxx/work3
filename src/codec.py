"""Упаковка полей команды в машинное слово."""

from .isa import OPCODE_BITS, OPERATIONS


def encode_instruction(instruction):
    """Записать код операции и операнды от младших битов к старшим."""
    spec = OPERATIONS[instruction.operation]
    word = spec.opcode
    shift = OPCODE_BITS
    for operand, (_, width) in zip(instruction.operands, spec.fields):
        word |= operand << shift
        shift += width
    return word.to_bytes(spec.size, "little")
