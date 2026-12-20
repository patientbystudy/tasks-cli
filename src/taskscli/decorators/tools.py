"""Декораторы для логирования, подсчёта вызовов и повторных попыток."""

import functools
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Декоратор, выводящий аргументы и результат вызова функции."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_repr = ", ".join(
            f"<list len={len(a)}>" if isinstance(a, list) else repr(a)
            for a in args
        )
        print(f"  [LOG] --> Вызов '{func.__name__}'({args_repr})")
        result = func(*args, **kwargs)
        res_repr = (
            f"<list len={len(result)}>"
            if isinstance(result, list)
            else repr(result)
        )
        print(f"  [LOG] <-- Результат: {res_repr}")
        return result

    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Декоратор, подсчитывающий количество вызовов функции."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(times: int = 3) -> Callable[[F], F]:
    """Декоратор с параметром: повторяет вызов функции при ошибке до times раз."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    last_exception = exc
                    print(
                        f"  [RETRY] (!) Сбой '{func.__name__}' "
                        f"[попытка {attempt}/{times}]: {exc}"
                    )
            if last_exception is not None:
                raise last_exception
            return None

        return wrapper  # type: ignore[return-value]

    return decorator
