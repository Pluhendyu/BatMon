import numpy as np
import matplotlib.pyplot as plt

from signal_model import generate_signal
from processing import simulate_adc


def frequency_experiment(t, u):
    """Исследование частоты дискретизации."""

    frequencies = [5, 10, 20, 50, 100]

    print("ЭКСПЕРИМЕНТ 1. Частота дискретизации")
    print("-" * 60)
    print("Частота | Отсчёты | Минимум, В | Отклонение, мВ")

    fig, axes = plt.subplots(3, 1, figsize=(10, 9), constrained_layout=True)

    for fs in frequencies:
        ta, sampled, codes, quantized = simulate_adc(t, u, fs=fs, bits=10)

        deviation = (sampled.min() - u.min()) * 1000

        print(
            f"{fs:5} Гц | {len(ta):7} | " f"{sampled.min():10.4f} | {deviation:12.3f}"
        )

        if fs in [5, 20, 50]:
            index = [5, 20, 50].index(fs)
            ax = axes[index]

            ax.plot(t, u, color="steelblue", label="Исходный сигнал")

            ax.step(
                ta,
                sampled,
                where="post",
                color="darkorange",
                label="После дискретизации",
            )

            ax.set_title(f"Частота дискретизации {fs} Гц")
            ax.set_xlim(4.5, 7.5)
            ax.set_xlabel("Время, с")
            ax.set_ylabel("Напряжение, В")
            ax.grid(alpha=0.3)
            ax.legend()

    fig.savefig("frequency_experiment.png", dpi=200)


def resolution_experiment(t, u):
    """Исследование разрядности АЦП."""

    bit_depths = [6, 8, 10, 12]
    errors = []

    print()
    print("ЭКСПЕРИМЕНТ 2. Разрядность АЦП")
    print("-" * 60)
    print("Биты | Шаг, мВ | Макс. ошибка, мВ | RMSE, мВ")

    for bits in bit_depths:
        ta, sampled, codes, quantized = simulate_adc(t, u, fs=20, bits=bits)

        step = 16 / (2**bits - 1) * 1000
        error = (quantized - sampled) * 1000

        max_error = np.max(np.abs(error))
        rmse = np.sqrt(np.mean(error**2))

        errors.append(rmse)

        print(f"{bits:4} | {step:7.3f} | " f"{max_error:16.3f} | {rmse:8.3f}")

    fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)

    bars = ax.bar([str(b) for b in bit_depths], errors, color="steelblue", width=0.6)

    ax.bar_label(bars, fmt="%.3f", padding=4)
    ax.set_ylim(0, max(errors) * 1.15)
    ax.set_title("Зависимость погрешности от разрядности АЦП")
    ax.set_xlabel("Разрядность, бит")
    ax.set_ylabel("RMSE, мВ")
    ax.grid(axis="y", alpha=0.3)

    fig.savefig("resolution_experiment.png", dpi=200)


if __name__ == "__main__":
    t, u = generate_signal()

    frequency_experiment(t, u)
    resolution_experiment(t, u)

    plt.show()
