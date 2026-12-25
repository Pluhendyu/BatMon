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
