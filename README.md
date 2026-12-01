# Практическая работа № 3 · Вариант 26

Ассемблер для учебной виртуальной машины. Исходная программа представляет
собой список команд YAML. У каждой команды есть поле `op` и операнды.

| Команда | Поля после `op` | Назначение |
| --- | --- | --- |
| `load` | `dst`, `value` | Загрузить константу в регистр. |
| `read` | `dst`, `addr` | Прочитать память по адресу из регистра `addr`. |
| `write` | `addr`, `src` | Записать регистр `src` по адресу из регистра `addr`. |
| `or` | `base`, `offset`, `dst` | Объединить регистр с памятью по адресу `reg[base] + offset`. |

Регистры нумеруются от 0 до 31. Константа лежит в диапазоне 0–511,
смещение — 0–63. Пример всех команд находится в [examples/spec.yaml](examples/spec.yaml).

    python -m pip install -r requirements.txt
    python -m src assemble -i examples/spec.yaml -o out/spec.bin --test
    python -m unittest discover -s tests -v
