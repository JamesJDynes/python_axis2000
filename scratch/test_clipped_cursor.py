import unittest
import numpy as np
import matplotlib.pyplot as plt

class TestClippedCursor(unittest.TestCase):
    def test_cursor_clipped_to_image_extent(self):
        fig, ax = plt.subplots()
        d = np.random.rand(20, 20)
        extent = [10.0, 50.0, 100.0, 200.0]
        ax.imshow(d, extent=extent, aspect='equal')
        
        vline, = ax.plot([], [], color='red', linestyle='--', visible=False)
        hline, = ax.plot([], [], color='red', linestyle='--', visible=False)

        x_min, x_max = min(extent[0], extent[1]), max(extent[0], extent[1])
        y_min, y_max = min(extent[2], extent[3]), max(extent[2], extent[3])

        def update_cursor(x, y):
            if x_min <= x <= x_max and y_min <= y <= y_max:
                vline.set_data([x, x], [y_min, y_max])
                hline.set_data([x_min, x_max], [y, y])
                vline.set_visible(True)
                hline.set_visible(True)
            else:
                vline.set_visible(False)
                hline.set_visible(False)

        # Test inside bounds at (30.0, 150.0)
        update_cursor(30.0, 150.0)
        self.assertTrue(vline.get_visible())
        self.assertTrue(hline.get_visible())

        # Check vline spans ONLY y_min to y_max
        self.assertEqual(list(vline.get_xdata()), [30.0, 30.0])
        self.assertEqual(list(vline.get_ydata()), [100.0, 200.0])

        # Check hline spans ONLY x_min to x_max
        self.assertEqual(list(hline.get_xdata()), [10.0, 50.0])
        self.assertEqual(list(hline.get_ydata()), [150.0, 150.0])

        # Test outside bounds (5.0, 150.0)
        update_cursor(5.0, 150.0)
        self.assertFalse(vline.get_visible())
        self.assertFalse(hline.get_visible())

if __name__ == '__main__':
    unittest.main()
