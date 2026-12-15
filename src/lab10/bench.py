import timeit
from collections import deque

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n):
    """Сравнивает удаление n элементов из начала list и deque."""
    lst = list(range(n))
    q = deque(range(n))

    t_list = timeit.timeit(lambda: lst.pop(0), number=n)
    t_deque = timeit.timeit(lambda: q.popleft(), number=n)
    return t_list, t_deque


def bench_prepend(n):
    """Сравнивает n вставок в начало обычного и связного списков."""
    lst = []
    head = None

    def prepend():
        nonlocal head
        head = ll_prepend(head, 1)

    t_list = timeit.timeit(lambda: lst.insert(0, 1), number=n)
    t_linked = timeit.timeit(prepend, number=n)
    return t_list, t_linked


def main():
    """Выводит результаты замеров в секундах и сохраняет их в CSV."""
    header = ("Операция", "n", "list (с)", "deque/ll (с)", "Ускорение")
    row_format = "{:<16} {:>8} {:>12} {:>14} {:>11}"
    rows = []

    print(row_format.format(*header))
    for operation, bench in (("Удаление", bench_queue), ("Вставка", bench_prepend)):
        for n in (10_000, 100_000):
            t_list, t_other = bench(n)
            speedup = t_list / t_other
            row = (operation, n, f"{t_list:.6f}", f"{t_other:.6f}", f"{speedup:.2f}")
            rows.append(row)
            print(row_format.format(*row))

    write_csv(rows, "data/lab10/bench.csv", header=header)


if __name__ == "__main__":
    main()
