"""Исполнение программы с отдельными регистрами и памятью данных."""

from .codec import decode_instruction
from .isa import REGISTER_COUNT


class Machine:
    """32 регистра и разреженная память, изначально заполненная нулями."""

    def __init__(self):
        self.registers = [0] * REGISTER_COUNT
        self.memory = {}

    def execute(self, instruction):
        """Изменить состояние по одной декодированной команде."""
        name = instruction.operation
        if name == "or":
            base, offset, dst = instruction.operands
            address = self.registers[base] + offset
            self.registers[dst] |= self.memory.get(address, 0)
            return
        first, second = instruction.operands
        if name == "load":
            self.registers[first] = second
        elif name == "read":
            self.registers[first] = self.memory.get(self.registers[second], 0)
        else:
            self.memory[self.registers[first]] = self.registers[second]

    def dump(self, start, end):
        """Вернуть значения по всем адресам включительного диапазона."""
        return {address: self.memory.get(address, 0)
                for address in range(start, end + 1)}


def run_program(program):
    """Выполнять команды с нулевого байта до конца программы."""
    machine = Machine()
    offset = 0
    while offset < len(program):
        instruction, offset = decode_instruction(program, offset)
        machine.execute(instruction)
    return machine
