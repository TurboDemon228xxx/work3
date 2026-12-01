"""Проверка полей, формата YAML и границ операндов."""

import unittest
from pathlib import Path

from src.assembly import parse_assembly
from src.isa import describe_fields


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblyTests(unittest.TestCase):
    """Проверки промежуточного представления."""

    def test_examples_from_specification(self):
        text = (EXAMPLES / "spec.yaml").read_text(encoding="utf-8")
        lines = [describe_fields(item) for item in parse_assembly(text)]
        self.assertEqual(lines, [
            "A=14, B=11, C=153",
            "A=12, B=31, C=3",
            "A=0, B=16, C=29",
            "A=6, B=20, C=1, D=3",
        ])

    def test_largest_fields(self):
        text = "- {op: or, base: 31, offset: 63, dst: 31}"
        self.assertEqual(parse_assembly(text)[0].operands, (31, 63, 31))

    def test_empty_program(self):
        self.assertEqual(parse_assembly("[]"), [])

    def test_rejects_bad_commands(self):
        cases = [
            "op: load",
            "- {op: invalid}",
            "- {op: read, dst: 31}",
            "- {op: write, addr: 32, src: 0}",
            "- {op: load, dst: 0, value: 512}",
            "- {op: load, dst: 0, value: -1}",
            "- {op: read, dst: true, addr: 0}",
            "- {op: load, dst: 0, dst: 1, value: 0}",
            "- {op: or, base: 1, offset: 64, dst: 0}",
            "- {op: load, dst: 0",
        ]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_assembly(text)
