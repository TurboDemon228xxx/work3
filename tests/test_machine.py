"""Проверки интерпретатора и модели памяти."""

import unittest
from pathlib import Path

from src.assembly import parse_assembly
from src.codec import decode_instruction, encode_instruction
from src.machine import run_program


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def execute_example(filename):
    """Собрать YAML-пример и исполнить его бинарное представление."""
    text = (EXAMPLES / filename).read_text(encoding="utf-8")
    binary = b"".join(map(encode_instruction, parse_assembly(text)))
    return run_program(binary)


class MachineTests(unittest.TestCase):
    """Проверить копирование, декодирование и обработку ошибок."""

    def test_roundtrip(self):
        source = (EXAMPLES / "spec.yaml").read_text(encoding="utf-8")
        for item in parse_assembly(source):
            code = encode_instruction(item)
            self.assertEqual(decode_instruction(code, 0), (item, len(code)))

    def test_copy_into_another_range(self):
        machine = execute_example("copy.yaml")
        self.assertEqual(list(machine.dump(10, 12).values()), [7, 21, 99])
        self.assertEqual(list(machine.dump(20, 22).values()), [7, 21, 99])
        self.assertEqual(machine.dump(19, 19), {19: 0})

    def test_zero_initialized_memory(self):
        machine = run_program(bytes.fromhex("1C 00"))
        self.assertEqual(machine.registers[1], 0)
        self.assertEqual(machine.dump(3, 5), {3: 0, 4: 0, 5: 0})

    def test_or_uses_base_offset_and_previous_destination_value(self):
        machine = execute_example("alu.yaml")
        self.assertEqual(machine.dump(50, 50), {50: 77})
        self.assertEqual(machine.dump(40, 42), {40: 128, 41: 0, 42: 65})

    def test_three_vectors_are_written_to_a_separate_range(self):
        examples = (
            ("vector_a.yaml", [0, 1, 2, 3, 4, 5, 6],
             [240, 241, 242, 243, 244, 245, 246]),
            ("vector_b.yaml", [15, 16, 31, 32, 63, 64, 127],
             [255, 240, 255, 240, 255, 240, 255]),
            ("vector_c.yaml", [128, 225, 240, 255, 256, 300, 511],
             [240, 241, 240, 255, 496, 508, 511]),
        )
        for filename, inputs, outputs in examples:
            with self.subTest(filename=filename):
                machine = execute_example(filename)
                self.assertEqual(list(machine.dump(16, 22).values()), inputs)
                self.assertEqual(list(machine.dump(32, 38).values()), outputs)

    def test_invalid_binary(self):
        cases = {
            "0F": "неизвестный код",
            "0E 00": "неполная команда",
            "0E 00 04": "резервные биты",
            "0C 00 0E": "Байт 2",
        }
        for data, message in cases.items():
            with self.subTest(data=data), self.assertRaisesRegex(
                ValueError, message
            ):
                run_program(bytes.fromhex(data))
