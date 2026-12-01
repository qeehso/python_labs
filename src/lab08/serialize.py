"""Сохранение и загрузка студентов в UTF-8 с политикой strict."""

import csv
import json
from pathlib import Path

from src.lab04.io_txt_csv import ensure_parent_dir
from src.lab08.models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    '''Список записей студентов в JSON-файл.

    Args:
        students: Список словарей с данными
        path: Путь к выходному JSON-файлу

    Returns:
        None

    Raises:
        ValueError:
            Ожидался список записей студентов
            Ошибка при записи №{i + 1}: {e}
    '''
    if not isinstance(students, (list, tuple)):
        raise ValueError("Ожидался список записей студентов")

    data = []
    for i, student in enumerate(students):
        try:
            data.append(student_to_dict(student))
        except ValueError as e:
            raise ValueError(f"Ошибка при записи №{i + 1}: {e}") from e

    file_path = Path(path)
    ensure_parent_dir(path)

    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str | Path) -> list[dict]:
    """Читает массив JSON и возвращает список нормализованных записей.

    Политика strict: первая неверная запись вызывает ValueError с её номером
    (с единицы) и причиной. Неверный корневой тип также вызывает ValueError.
    Синтаксические ошибки дают JSONDecodeError (подкласс ValueError),
    ошибки чтения файла — OSError.
    """

    file_path = Path(path)

    with file_path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise ValueError("JSON должен быть списком")

    students = []
    for i, item in enumerate(raw_data):
        try:
            students.append(student_from_dict(item))
        except ValueError as e:
            raise ValueError(f"Ошибка при записи №{i + 1}: {e}") from e
        
    return students


def students_from_csv(path: str | Path) -> list[dict]:
    """Читает CSV с четырьмя обязательными столбцами в произвольном порядке.

    До проверки модели преобразует строковый GPA в float. Ошибки заголовка
    и записей вызывают ValueError; номер записи считается с единицы без
    заголовка. Пустой файл запрещён, один заголовок даёт пустой список.
    Ошибки доступа к файлу распространяются как OSError.
    """
    students = []

    with open(path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        try:
            fields = reader.fieldnames
        except csv.Error as error:
            raise ValueError(f"Заголовок CSV: {error}") from error

        if fields is None or sorted(fields) != sorted(STUDENT_FIELDS):
            raise ValueError(f"Заголовок CSV должен содержать поля {STUDENT_FIELDS}")

        record_number = 1
        try:
            for row in reader:
                row["gpa"] = float(row["gpa"])
                students.append(student_from_dict(row))
                record_number += 1
        except (csv.Error, ValueError, KeyError, TypeError) as error:
            raise ValueError(f"Ошибка при записи №{record_number}: {error}") from error

    return students

