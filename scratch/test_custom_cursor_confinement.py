import unittest
import numpy as np
import matplotlib.pyplot as plt
from unittest.mock import MagicMock

class TestCursorConfinement(unittest.TestCase):
    def test_cursor_visibility_inside_outside(self):
        fig, ax = plt.subplots()
        d = np.random.rand(20, 20)
        ax.imshow(d, extent=[0, 10, 0, 10], aspect='equal')
        
        vline = ax.axvline(5, color='red', linestyle='--', visible=False)
        hline = ax.axhline(5, color='red', linestyle='--', visible=False)

        x_min, x_max = 0.0, 10.0
        y_min, y_max = 0.0, 10.0

        def update_cursor(x, y):
            if x_min <= x <= x_max and y_min <= y <= y_max:
                vline.set_xdata([x, x])
                hline.set_ydata([y, y])
                vline.set_visible(True)
                hline.set_visible(True)
            else:
                vline.set_visible(False)
                hline.set_visible(False)

        # Test inside bounds (5, 5)
        update_cursor(5.0, 5.0)
        self.assertTrue(vline.get_visible())
        self.assertTrue(hline.get_visible())
        self.assertEqual(vline.get_xdata()[0], 5.0)
        self.assertEqual(hline.get_ydata()[0], 5.0)

        # Test outside bounds (12, 5)
        update_cursor(12.0, 5.0)
        self.assertFalse(vline.get_visible())
        self.assertFalse(hline.get_visible())

        # Test outside bounds (5, -2)
        update_cursor(5.0, -2.0)
        self.assertFalse(vline.get_visible())
        self.assertFalse(hline.get_visible())

if __name__ == '__main__':
    unittest.main()
