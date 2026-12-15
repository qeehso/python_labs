class Node:
    """Узел односвязного списка."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    """Создаёт односвязный список из обычного списка."""
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head) -> list:
    """Возвращает значения узлов от начала списка к концу."""
    values = []
    while head is not None:
        values.append(head.value)
        head = head.next
    return values


def ll_length(head) -> int:
    """Возвращает количество узлов в списке."""
    length = 0
    while head is not None:
        length += 1
        head = head.next
    return length


def ll_prepend(head, value) -> Node:
    """Добавляет узел в начало и возвращает новую голову."""
    return Node(value, head)


def ll_append(head, value) -> Node:
    """Добавляет узел в конец и возвращает голову списка."""
    if head is None:
        return Node(value)

    cur = head
    while cur.next is not None:
        cur = cur.next

    cur.next = Node(value)
    return head


def ll_insert(head, idx: int, value) -> Node:
    """Вставляет узел по индексу от 0 до длины списка включительно."""
    if idx < 0:
        raise IndexError("Индекс вне диапазона")

    dummy = Node(None, head)
    cur = dummy
    for _ in range(idx):
        if cur.next is None:
            raise IndexError("Индекс вне диапазона")
        cur = cur.next

    cur.next = Node(value, cur.next)
    return dummy.next


def ll_remove(head, value) -> Node | None:
    """Удаляет первое вхождение значения. Если его нет, вызывает ValueError."""
    dummy = Node(None, head)
    cur = dummy
    while cur.next is not None:
        if cur.next.value == value:
            cur.next = cur.next.next
            return dummy.next
        cur = cur.next

    raise ValueError("Значение не найдено в списке")


def ll_reverse(head) -> Node | None:
    """Разворачивает список на месте и возвращает новую голову."""
    prev = None
    cur = head

    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt

    return prev


def ll_repr(head) -> str:
    """Возвращает строковое представление списка."""
    nodes = [f"[{value}]" for value in ll_to_list(head)]
    return " -> ".join(nodes + ["None"])


if __name__ == "__main__":
    head = ll_from_list([1, 3])
    head = ll_insert(head, 1, 2)
    head = ll_prepend(head, 0)
    head = ll_append(head, 4)
    print("После вставок:", ll_repr(head))

    head = ll_remove(head, 0)
    print("Длина списка:", ll_length(head))
    print("До разворота:", ll_repr(head))
    head = ll_reverse(head)
    print("После разворота:", ll_repr(head))
