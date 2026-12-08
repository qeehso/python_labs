import argparse
import sys
import json

from src.lab08.models import format_student

from src.lab09.group import (
    add_student,
    list_students,
    find_students,
    remove_student,
    update_student,
    stats
)

def main():
    """Обрабатывает аргументы командной строки и выполняет
    выбранную CRUD-операцию или вывод статистики.
    Возвращает 0 при успешном выполнении и 1 при ошибке валидации.
    Сообщения об ошибках направляются в stderr.
    """
    parser = argparse.ArgumentParser(description="Управление базой данных студентов")
    parser.add_argument("--db", default="data/lab09/students.csv", help="Путь к CSV-файлу")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Парсер list
    list_parser = subparsers.add_parser("list", help="Вывести список студентов")
    list_parser.add_argument(
        "--sort",
        choices=["fio", "gpa"],
        default=None,
        help="Поле сортировки"
    )

    # Парсер add
    add_parser = subparsers.add_parser("add", help="Добавить студента")
    add_parser.add_argument("--fio", required=True)
    add_parser.add_argument("--birthdate", required=True)
    add_parser.add_argument("--group", required=True)
    add_parser.add_argument("--gpa", type=float, required=True)

    # Парсер find
    find_parser = subparsers.add_parser("find", help="Найти студентов по ФИО")
    find_parser.add_argument("--q", required=True)

    # Парсер remove
    remove_parser = subparsers.add_parser("remove", help="Удалить студента")
    remove_parser.add_argument("--fio", required=True)

    # Парсер update
    update_parser = subparsers.add_parser("update", help="Обновить данные студента")
    update_parser.add_argument("--fio", required=True)
    update_parser.add_argument("--birthdate")
    update_parser.add_argument("--group")
    update_parser.add_argument("--gpa", type=float)

    # Пасрер stats
    subparsers.add_parser("stats", help="Вывести статистику по студентам")

    args = parser.parse_args()

    try:
        # Обработка комманд
        if args.command == "add":
            student={
                "fio": args.fio,
                "birthdate": args.birthdate,
                "group": args.group,
                "gpa": args.gpa
            }

            add_student(args.db, student)
            print(f"Студент {args.fio} успешно добавлен!")

        elif args.command == "list":
            students = list_students(args.db, args.sort)
            [print(format_student(s)) for s in students]

        elif args.command == "find":
            students = find_students(args.db, args.q)
            for student in students:
                print(format_student(student))

        elif args.command == "remove":
            removed_count = remove_student(args.db, args.fio)
            print(f"Удалено записей: {removed_count}")

        elif args.command == "update":
            fields = {}

            if args.gpa is not None:
                fields['gpa'] = args.gpa

            if args.group is not None:
                fields['group'] = args.group

            if args.birthdate is not None:
                fields['birthdate'] = args.birthdate

            updated = update_student(args.db, args.fio, **fields)

            if updated:
                print(f"Студент {args.fio} успешно обновлён")
            else:
                print(f" Студент {args.fio} не найден")

        elif args.command == "stats":
            result = stats(args.db)
            print(json.dumps(result, ensure_ascii=False, indent=4))

    except (ValueError, KeyError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0
            
if __name__ == "__main__":
    sys.exit(main())