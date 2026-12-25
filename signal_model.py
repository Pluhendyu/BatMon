import numpy as np


def generate_signal(duration=20.0, dt=0.01, noise_std=0.08, seed=42):
    """Формирование модели напряжения автомобильной АКБ."""

    # Формирование временной оси
    t = np.arange(0, duration, dt)

    # Напряжение аккумулятора в состоянии покоя
    voltage = np.full(t.shape, 12.6)

    # Просадка напряжения при запуске двигателя
    voltage[(t >= 5) & (t < 6)] = 9.5

    # Экспоненциальное восстановление напряжения
    recovery = t >= 6
    elapsed = t[recovery] - 6

    voltage[recovery] = 14.2 - 4.7 * np.exp(-elapsed / 0.8)

    # Моделирование измерительного шума
    rng = np.random.default_rng(seed)
    voltage += rng.normal(0, noise_std, size=t.size)

    return t, voltage
