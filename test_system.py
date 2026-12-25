import unittest
import numpy as np

from signal_model import generate_signal
from processing import process_signal


class TestBatteryMonitoring(unittest.TestCase):

    def test_signal_length(self):
        """Проверка количества отсчётов."""
        t, u = generate_signal()
        self.assertEqual(len(t), 2000)
        self.assertEqual(len(u), 2000)

    def test_reproducibility(self):
        """Проверка воспроизводимости сигнала."""
        _, u1 = generate_signal()
        _, u2 = generate_signal()
        np.testing.assert_array_equal(u1, u2)

    def test_voltage_drop(self):
        """Проверка просадки напряжения."""
        t, u = generate_signal(noise_std=0)
        self.assertTrue(np.all(u[t < 5] == 12.6))
        self.assertTrue(np.all(u[(t >= 5) & (t < 6)] == 9.5))

    def test_buffer(self):
        """Проверка кольцевого буфера."""
        _, u = generate_signal()
        _, buffer = process_signal(u)
        self.assertEqual(len(buffer), 100)
        np.testing.assert_array_equal(list(buffer), u[-100:])

    def test_ema(self):
        """Проверка алгоритма EMA."""
        values = [10.0, 12.0, 10.0]
        filtered, _ = process_signal(values, alpha=0.5)
        np.testing.assert_allclose(filtered, [10, 11, 10.5])

    def test_noise_reduction(self):
        """Проверка снижения шума."""
        t, u = generate_signal()
        filtered, _ = process_signal(u)
        self.assertLess(filtered[t < 5].std(), u[t < 5].std())

    def test_invalid_parameters(self):
        """Проверка обработки некорректных параметров."""
        with self.assertRaises(ValueError):
            process_signal([12.6], alpha=1.5)

        with self.assertRaises(ValueError):
            process_signal([12.6], buffer_size=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
