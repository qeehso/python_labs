from collections import deque


def stack_push(st: list, item) -> None:
    """Добавляет элемент на вершину стека."""
    st.append(item)


def stack_pop(st: list):
    """Удаляет и возвращает верхний элемент стека."""
    if stack_is_empty(st):
        raise IndexError("Стек пуст")
    return st.pop()


def stack_peek(st: list):
    """Возвращает верхний элемент или None, если стек пуст."""
    return st[-1] if st else None


def stack_is_empty(st: list) -> bool:
    """Проверяет, пуст ли стек."""
    return not st


def queue_enqueue(q: deque, item) -> None:
    """Добавляет элемент в конец очереди."""
    q.append(item)


def queue_dequeue(q: deque):
    """Удаляет и возвращает первый элемент очереди."""
    if queue_is_empty(q):
        raise IndexError("Очередь пуста")
    return q.popleft()


def queue_peek(q: deque):
    """Возвращает первый элемент или None, если очередь пуста."""
    return q[0] if q else None


def queue_is_empty(q: deque) -> bool:
    """Проверяет, пуста ли очередь."""
    return not q


def is_balanced(s: str) -> bool:
    """Проверяет порядок и парность скобок, игнорируя остальные символы."""
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []

    for char in s:
        if char in "([{":
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st) or stack_pop(st) != pairs[char]:
                return False

    return stack_is_empty(st)


if __name__ == "__main__":
    st = []
    q = deque()

    for item in (1, 2, 3):
        stack_push(st, item)
        queue_enqueue(q, item)

    print("Стек:", st)
    print("stack_pop:", stack_pop(st))
    print("stack_peek:", stack_peek(st))
    print("Очередь:", list(q))
    print("queue_dequeue:", queue_dequeue(q))
    print("queue_peek:", queue_peek(q))

    for s in ("([]{})", "([)]", "((", "", "a[b + c]"):
        print(f"is_balanced({s!r}):", is_balanced(s))
