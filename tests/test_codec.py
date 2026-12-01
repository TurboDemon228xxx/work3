"""Проверка машинного кода на байтах спецификации."""

import unittest
from pathlib import Path

from src.assembly import parse_assembly
from src.codec import encode_instruction
from src.isa import Instruction

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
REFERENCE_BYTES = ("BE 32 01", "FC 07", "00 3B", "46 83 01")


class CodecTests(unittest.TestCase):
    """Проверить эталонные значения и верхние границы полей."""

    def test_examples_from_specification(self):
        instructions = parse_assembly(
            (EXAMPLES / "spec.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(list(map(encode_instruction, instructions)),
                         [bytes.fromhex(line) for line in REFERENCE_BYTES])

    def test_maximum_constant(self):
        data = encode_instruction(Instruction("load", (31, 511)))
        self.assertEqual(data, bytes.fromhex("FE FF 03"))
