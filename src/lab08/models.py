from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio: str, birthdate: str, group: str, gpa: int | float) -> dict:
    """Создаёт проверенную запись с обрезанными пробелами и GPA типа float.

    Неверные типы, значения и дата рождения в будущем вызывают ValueError.
    Строковые числа и bool в качестве GPA не принимаются.
    """
    rec = {
        "fio": fio, 
        "birthdate": birthdate, 
        "group": group,
        "gpa": gpa
    }

    return student_from_dict(rec)


def validate_student(rec: dict) -> None:
    """Проверяет ровно четыре поля записи, не изменяя исходный словарь.

    ФИО и группа должны быть непустыми строками, дата — существующей датой
    YYYY-MM-DD не позднее сегодняшней, GPA — числом от 0 до 5, кроме bool.
    При нарушении любого условия возбуждает ValueError с причиной.
    """
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарём")

    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError(
            f"Запись студента должна содержать эти поля: {STUDENT_FIELDS}"
        )
    
    fio = rec["fio"]
    birthdate = rec["birthdate"]
    group = rec["group"]
    gpa = rec["gpa"]

    if not isinstance(fio, str) or not fio.strip():
        raise ValueError("ФИО должно быть не пустой строкой")

    if not isinstance(group, str) or not group.strip():
        raise ValueError("Группа должна быть не пустой строкой")
    
    if not isinstance(birthdate, str):
        raise ValueError("День рождения должен быть строкой")

    try:
        parsed_date = date.fromisoformat(birthdate)
    except ValueError as error:
        raise ValueError(
            "birthdate должна быть существующей датой в формате YYYY-MM-DD"
        ) 

    if parsed_date.isoformat() != birthdate:
        raise ValueError("День рождения должен быть в формате YYYY-MM-DD")
    
    if parsed_date > date.today():
        raise ValueError("День рождения не может быть в будущем")

    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa должно быть либо int, либо float")

    if not (0 <= gpa <= 5):
        raise ValueError(
            f"Поле 'gpa' должно быть в диапазоне от 0 до 5, получено: {gpa}"
        )


def student_age(rec: dict, today: date | None = None) -> int:
    """Возвращает полные годы на дату today (по умолчанию date.today()).

    today должна быть объектом date не раньше рождения, иначе ValueError.
    Для рождения 29 февраля в невисокосный год возраст меняется 1 марта.
    Запись проверяется относительно текущей календарной даты.
    """
    validate_student(rec)

    birthdate = date.fromisoformat(rec["birthdate"])

    if today is None:
        today = date.today()

    if type(today) is not date:
        raise ValueError("today должна быть объектом datetime.date")
    if today < birthdate:
        raise ValueError("Дата расчёта возраста не может быть раньше рождения")

    age = today.year - birthdate.year

    if (today.month, today.day) < (birthdate.month, birthdate.day):
        age -= 1

    return age


def format_student(rec: dict) -> str:
    """Возвращает фамилию с инициалами, группу, возраст и GPA с двумя знаками.

    Возраст рассчитывается на сегодня; неверная запись вызывает ValueError.
    Одно слово в ФИО выводится без инициалов. Исходная запись не меняется.
    """
    validate_student(rec)

    parts = rec["fio"].split()

    surname = parts[0]
    initials = "".join(part[0].upper() + "." for part in parts[1:])

    short_fio = f"{surname} {initials}".strip()

    age = student_age(rec)

    if 11 <= age % 100 <= 14:
        age_word = "лет"
    elif age % 10 == 1:
        age_word = "год"
    elif 2 <= age % 10 <= 4:
        age_word = "года"
    else:
        age_word = "лет"

    return (
        f"{short_fio} ({rec['group']}), "
        f"{age} {age_word}, GPA {rec['gpa']:.2f}"
    )


def student_to_dict(rec: dict) -> dict:
    """Проверяет запись и возвращает её копию для сериализации.

    Сохраняет значения без нормализации; неверная запись вызывает ValueError.
    Поверхностной копии достаточно: все четыре значения неизменяемые.
    """
    validate_student(rec)

    return rec.copy()


def student_from_dict(d: dict) -> dict:
    """Возвращает новую проверенную запись, нормализуя ФИО, группу и GPA.

    Убирает крайние пробелы у ФИО и группы, приводит числовой GPA к float.
    Лишние/пропущенные ключи и неверные значения вызывают ValueError.
    Исходный словарь не меняется; строковый GPA не допускается.
    """
    validate_student(d)

    rec = d.copy()
    rec["fio"] = rec["fio"].strip()
    rec["group"] = rec["group"].strip()
    rec["gpa"] = float(rec["gpa"])

    return rec


def update_student(rec: dict, **fields) -> dict:
    """Возвращает новую запись с изменёнными полями, сохраняя исходную.

    Неизвестное поле вызывает KeyError, неверная запись или значение —
    ValueError. Результат нормализуется так же, как при создании студента.
    """
    validate_student(rec)

    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле записи Student: '{key}'")
            
    new_rec = rec.copy()
    new_rec.update(fields)

    return student_from_dict(new_rec)


