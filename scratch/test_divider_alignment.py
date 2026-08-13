import unittest
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1 import make_axes_locatable

class TestDividerAlignment(unittest.TestCase):
    def test_divider_axes_extents_match(self):
        fig = plt.Figure(figsize=(5, 4))
        ax_main = fig.add_subplot(111)
        
        divider = make_axes_locatable(ax_main)
        ax_yz = divider.append_axes("left", size="20%", pad=0.1, sharey=ax_main)
        ax_xz = divider.append_axes("bottom", size="20%", pad=0.1, sharex=ax_main)

        # Draw dummy 2D data
        d = np.random.rand(50, 50)
        ax_main.imshow(d, extent=[0, 10, 0, 10], aspect='equal')
        
        ax_xz.plot(np.linspace(0, 10, 50), d[:, 25])
        ax_yz.plot(d[25, :], np.linspace(0, 10, 50))

        fig.canvas.draw()

        box_main = ax_main.get_window_extent()
        box_xz = ax_xz.get_window_extent()
        box_yz = ax_yz.get_window_extent()

        # Check horizontal x-bounds of ax_xz match ax_main
        self.assertAlmostEqual(box_main.x0, box_xz.x0, delta=1.0)
        self.assertAlmostEqual(box_main.x1, box_xz.x1, delta=1.0)

        # Check vertical y-bounds of ax_yz match ax_main
        self.assertAlmostEqual(box_main.y0, box_yz.y0, delta=1.0)
        self.assertAlmostEqual(box_main.y1, box_yz.y1, delta=1.0)

if __name__ == '__main__':
    unittest.main()
