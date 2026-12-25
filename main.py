import numpy as np

from signal_model import generate_signal
from processing import process_signal, simulate_adc
from visualization import plot_adc_results


def main():
    """Моделирование измерительного канала АКБ."""

    # Параметры АЦП
    fs = 20
    bits = 10
    v_ref = 16.0
    alpha = 0.15

    # Формирование исходного сигнала
    t, voltage = generate_signal()

    # Дискретизация и квантование
    ta, sampled, codes, quantized = simulate_adc(t, voltage, fs, bits, v_ref)

    # Буферизация и фильтрация результата АЦП
    filtered, buffer = process_signal(quantized, alpha=alpha)

    # Расчёт характеристик АЦП
    levels = 2**bits
    step = v_ref / (levels - 1)

    error = quantized - sampled
    max_error = np.max(np.abs(error))
    rmse = np.sqrt(np.mean(error**2))

    # Вывод результатов
    print("Моделирование измерительного канала АКБ")
    print("-" * 45)

    print(f"Частота дискретизации: {fs} Гц")
    print(f"Разрядность АЦП: {bits} бит")
    print(f"Количество уровней: {levels}")
    print(f"Исходных отсчётов: {len(voltage)}")
    print(f"Отсчётов после АЦП: {len(quantized)}")
    print(f"Размер буфера: {len(buffer)}")

    print("-" * 45)

    print(f"Шаг квантования: {step * 1000:.3f} мВ")
    print(f"Максимальная ошибка: {max_error * 1000:.3f} мВ")
    print(f"СКО ошибки (RMSE): {rmse * 1000:.3f} мВ")

    print("-" * 45)

    print(f"Минимум исходного сигнала: {voltage.min():.3f} В")
    print(f"Минимум после АЦП: {quantized.min():.3f} В")
    print(f"Минимум после EMA: {filtered.min():.3f} В")

    # Построение графиков
    plot_adc_results(t, voltage, ta, sampled, quantized, filtered)


if __name__ == "__main__":
    main()
