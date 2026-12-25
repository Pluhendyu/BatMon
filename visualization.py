import matplotlib.pyplot as plt


def plot_voltage(t, u, y):
    """Визуализация напряжения аккумулятора."""

    fig, axes = plt.subplots(2, 1, figsize=(10, 7), constrained_layout=True)

    # Построение исходного и обработанного сигналов
    for ax in axes:
        ax.plot(t, u, color="steelblue", lw=1, label="Исходный сигнал")

        ax.plot(t, y, color="darkorange", lw=2, label="После EMA")

        ax.set_ylabel("Напряжение, В")
        ax.set_xlabel("Время, с")
        ax.grid(alpha=0.3)

    # Общий график напряжения
    axes[0].set_title("Напряжение АКБ при запуске двигателя")
    axes[0].legend()

    # Увеличенный фрагмент сигнала
    axes[1].set_title("Сглаживание шума в состоянии покоя")
    axes[1].set_xlim(1, 3)
    axes[1].set_ylim(12.3, 12.9)

    # Сохранение графиков для отчёта
    fig.savefig("voltage.png", dpi=200)

    plt.show()


def plot_adc_results(t, u, ta, sampled, quantized, filtered):
    """Визуализация результатов преобразования АЦП."""

    fig, axes = plt.subplots(3, 1, figsize=(11, 10), constrained_layout=True)

    # Сравнение сигналов
    for ax in axes[:2]:
        ax.plot(t, u, color="steelblue", linewidth=1, label="Исходный сигнал")

        ax.step(
            ta, quantized, where="post", color="green", linewidth=1.3, label="После АЦП"
        )

        ax.plot(ta, filtered, color="darkorange", linewidth=2, label="После EMA")

        ax.set_xlabel("Время, с")
        ax.set_ylabel("Напряжение, В")
        ax.grid(alpha=0.3)
        ax.legend()

    # Общий график
    axes[0].set_title("Сравнение сигналов напряжения АКБ")

    # Участок запуска двигателя
    axes[1].set_title("Просадка напряжения при запуске двигателя")
    axes[1].set_xlim(4.5, 7.5)

    # Расчёт погрешности квантования
    error = (quantized - sampled) * 1000

    axes[2].plot(ta, error, color="crimson", linewidth=0.9)

    axes[2].axhline(0, color="black", linewidth=0.8)
    axes[2].set_title("Погрешность квантования АЦП")
    axes[2].set_xlabel("Время, с")
    axes[2].set_ylabel("Погрешность, мВ")
    axes[2].grid(alpha=0.3)

    # Сохранение результатов
    fig.savefig("adc_results.png", dpi=200)

    plt.show()
