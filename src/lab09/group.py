import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student

HEADER = STUDENT_FIELDS


def ensure_storage(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(STUDENT_FIELDS)


def load_students(path) -> list[dict]:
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
    ensure_storage(path)
    path = Path(path)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)


def list_students(path, sort_by=None) -> list[dict]:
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
    validate_student(student)

    students = load_students(path)

    for existing_student in students:
        if existing_student["fio"] == student["fio"].strip():
            raise ValueError("Студент с таким ФИО уже существует")
        
    students.append(student)

    save_students(path, students)


def find_students(path, substr):
    students = load_students(path)
    substr = substr.lower()

    return [s for s in students if substr in s["fio"].lower()]


def remove_student(path, fio) -> int:
    students = load_students(path)
    
    remaining_students = [s for s in students if s["fio"] != fio]
    removed_count = len(students) - len(remaining_students)

    if removed_count > 0:
        save_students(path, remaining_students)

    return removed_count


def update_student(path, fio: str, **fields) -> bool:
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
    