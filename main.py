from signal_model import generate_signal
from processing import process_signal
from visualization import plot_voltage


def main():
    """Запуск системы мониторинга напряжения АКБ."""

    # Формирование исходного сигнала
    t, voltage = generate_signal()

    # Буферизация и фильтрация
    filtered, buffer = process_signal(voltage)

    # Оценка эффективности фильтрации
    std_before = voltage[t < 5].std()
    std_after = filtered[t < 5].std()

    efficiency = (1 - std_after / std_before) * 100

    # Вывод результатов
    print("Система мониторинга напряжения АКБ")
    print("-" * 40)
    print(f"Количество отсчётов: {len(voltage)}")
    print(f"Размер буфера: {len(buffer)}")
    print(f"Минимальное напряжение: {voltage.min():.2f} В")
    print(f"Максимальное напряжение: {voltage.max():.2f} В")
    print(f"Минимум после EMA: {filtered.min():.2f} В")
    print(f"СКО до фильтрации: {std_before:.4f} В")
    print(f"СКО после фильтрации: {std_after:.4f} В")
    print(f"Снижение СКО: {efficiency:.2f} %")

    # Отображение результатов
    plot_voltage(t, voltage, filtered)


if __name__ == "__main__":
    main()
