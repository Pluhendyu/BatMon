from collections import deque

import numpy as np


def process_signal(values, alpha=0.15, buffer_size=100):
    """Буферизация и фильтрация измерений методом EMA."""

    # Проверка параметров
    if not 0 < alpha <= 1 or buffer_size < 1:
        raise ValueError("Проверьте параметры фильтра и буфера")

    # Создание кольцевого буфера
    buffer = deque(maxlen=buffer_size)

    # Список отфильтрованных значений
    filtered = []

    # Последовательный приём измерений
    for value in values:
        buffer.append(value)

        # Инициализация фильтра
        if not filtered:
            filtered.append(buffer[-1])
        else:
            # Экспоненциальное сглаживание
            filtered.append(alpha * buffer[-1] + (1 - alpha) * filtered[-1])

    return np.array(filtered), buffer
