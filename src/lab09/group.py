import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student

HEADER = STUDENT_FIELDS


def ensure_storage(path):
    """Создаёт CSV-файл с заголовком и недостающие директории,
    если файл не существует. Существующий файл не изменяет.
    """
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(STUDENT_FIELDS)


def load_students(path) -> list[dict]:
    """ Загружает студентов из CSV, преобразует типы данных
    и валидирует записи. Возвращает список словарей.
    При некорректной структуре или данных вызывает ValueError.
    """    
    ensure_storage(path)
    path = Path(path)

    students = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("Некорректный заголовок CSV")

        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Некорректное количество полей")

            row["gpa"] = float(row["gpa"])  # обработка строкового типа GPA после DictReader

            student = student_from_dict(row)
            students.append(student)

    return students


def save_students(path, students):
    """Перезаписывает CSV-файл, сохраняя заголовок
    и переданный список студентов.
    """
    ensure_storage(path)
    path = Path(path)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)


def list_students(path, sort_by=None) -> list[dict]:
    """Возвращает список студентов с опциональной сортировкой.
    По ФИО сортирует по возрастанию, по GPA по убыванию.
    При одинаковом GPA сортирует по ФИО.
    Неизвестное поле сортировки вызывает ValueError.
    """
    students = load_students(path)

    if sort_by is None:
        return students

    if sort_by not in ("fio", "gpa"):
        raise ValueError("Некорректное поле сортировки")
    
    if sort_by == "gpa":
        return sorted(students, key=lambda s: (-s["gpa"], s["fio"]))
    
    if sort_by == "fio":
        return sorted(students, key=lambda s: s["fio"])


def add_student(path, student):
    """Добавляет студента в хранилище после валидации.
    При некорректных данных или дубликате ФИО вызывает ValueError.
    """
    validate_student(student)

    students = load_students(path)

    for existing_student in students:
        if existing_student["fio"] == student["fio"].strip():
            raise ValueError("Студент с таким ФИО уже существует")
        
    students.append(student)

    save_students(path, students)


def find_students(path, substr): 
    """Возвращает список студентов, ФИО которых содержит
    заданную подстроку без учёта регистра.
    """
    students = load_students(path)
    substr = substr.lower()

    return [s for s in students if substr in s["fio"].lower()]


def remove_student(path, fio) -> int:
    """Удаляет все записи с указанным ФИО.
    Возвращает количество удалённых записей.
    """
    students = load_students(path)
    
    remaining_students = [s for s in students if s["fio"] != fio]
    removed_count = len(students) - len(remaining_students)

    if removed_count > 0:
        save_students(path, remaining_students)

    return removed_count


def update_student(path, fio: str, **fields) -> bool:
    """Обновляет переданные поля первой записи с указанным ФИО.
    Валидирует результат и сохраняет изменения.
    Возвращает True при успешном обновлении, иначе False.
    Неизвестное поле вызывает KeyError, неверное значение — ValueError.
    """
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {key}, нужно чтобы оно было в {STUDENT_FIELDS}")

    students = load_students(path)

    for i, student in enumerate(students):
        if student["fio"] == fio:
            updated_student = student.copy()
            updated_student.update(fields)

            validate_student(updated_student)

            students[i] = updated_student
            save_students(path, students)

            return True

    return False


def stats(path) -> dict:
    """Возвращает статистику по студентам: их количество,
    минимальный, максимальный и средний GPA,
    распределение по группам и топ-5 студентов по GPA.
    Для пустого хранилища показатели GPA равны None.
    """
    students = load_students(path)

    gpas = [s["gpa"] for s in students]
    groups = {}

    for student in students:
        group = student["group"]
        groups[group] = groups.get(group, 0) + 1

    top_students = sorted(
        students,
        key=lambda s: (-s["gpa"], s["fio"])
    )[:5]

    return {
        "count": len(students),
        "min_gpa": min(gpas) if gpas else None,
        "max_gpa": max(gpas) if gpas else None,
        "avg_gpa": sum(gpas) / len(gpas) if gpas else None,
        "groups": groups,
        "top_5_students": [
            {"fio": s["fio"], "gpa": s["gpa"]}
            for s in top_students
        ]
    }
    