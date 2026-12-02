"""Разбор и проверка YAML перед кодированием."""

import yaml

from .isa import OPERATIONS, Instruction


MIN_OPERAND = 0


class AssemblyLoader(yaml.SafeLoader):
    """Загрузчик стандартных YAML-типов с проверкой повторных ключей."""

    def construct_mapping(self, node, deep=False):
        """Сообщить об опечатках, при которых поле указано два раза."""
        mapping = super().construct_mapping(node, deep=deep)
        if len(mapping) != len(node.value):
            line = node.start_mark.line + 1
            raise ValueError(f"Строка {line}: повторное имя поля")
        return mapping


def read_operand(mapping, key, width):
    """Проверить целый операнд на соответствие ширине поля."""
    value = mapping[key]
    if type(value) is not int or not MIN_OPERAND <= value < (1 << width):
        raise ValueError(f"{key}: ожидается целое число 0–{(1 << width) - 1}")
    return value


def parse_instruction(mapping):
    """Преобразовать одно отображение YAML в команду."""
    if not isinstance(mapping, dict):
        raise ValueError("ожидается набор полей команды")
    name = mapping.get("op")
    if not isinstance(name, str) or name not in OPERATIONS:
        raise ValueError(f"неизвестная команда {name!r}")
    fields = OPERATIONS[name].fields
    expected = {"op", *(key for key, _ in fields)}
    if mapping.keys() != expected:
        names = ", ".join(["op", *(key for key, _ in fields)])
        raise ValueError(f"для {name} нужны поля {names}")
    operands = tuple(read_operand(mapping, key, width) for key, width in fields)
    return Instruction(name, operands)


def parse_assembly(text):
    """Прочитать список команд, включая пустую программу []."""
    try:
        lines = yaml.load(text, Loader=AssemblyLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"ошибка формата YAML: {exc}") from exc
    if not isinstance(lines, list):
        raise ValueError("программа должна быть списком команд YAML")
    instructions = []
    for index, line in enumerate(lines, start=1):
        try:
            instructions.append(parse_instruction(line))
        except ValueError as exc:
            raise ValueError(f"Команда {index}: {exc}") from exc
    return instructions
