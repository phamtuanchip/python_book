# ch09.py
from collections.abc import Iterable, Iterator

def positive_amounts(values: Iterable[int]) -> Iterator[int]:
    for value in values:
        if value > 0:
            yield value

stream = positive_amounts(iter([45_000, -1, 25_000]))
print(next(stream))
print(sum(stream))
print(list(stream))
