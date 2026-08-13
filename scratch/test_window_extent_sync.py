import unittest
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg

class TestWindowExtentSync(unittest.TestCase):
    def test_window_extent_calculation(self):
        fig_main = plt.Figure(figsize=(3.6, 2.8))
        canvas_main = FigureCanvasAgg(fig_main)
        ax_main = fig_main.add_subplot(111)

        fig_xz = plt.Figure(figsize=(3.6, 0.55))
        canvas_xz = FigureCanvasAgg(fig_xz)
        ax_xz = fig_xz.add_subplot(111)

        fig_yz = plt.Figure(figsize=(1.2, 2.8))
        canvas_yz = FigureCanvasAgg(fig_yz)
        ax_yz = fig_yz.add_subplot(111)

        # Render 2D image with equal aspect ratio
        d = np.random.rand(50, 50)
        ax_main.imshow(d, extent=[0, 10, 0, 10], aspect='equal')
        
        canvas_main.draw()
        canvas_xz.draw()
        canvas_yz.draw()

        box = ax_main.get_window_extent()
        fig_w = fig_main.bbox.width
        fig_h = fig_main.bbox.height

        left_frac = box.x0 / fig_w
        width_frac = box.width / fig_w
        bottom_frac = box.y0 / fig_h
        height_frac = box.height / fig_h

        ax_xz.set_position([left_frac, 0.10, width_frac, 0.85])
        ax_yz.set_position([0.15, bottom_frac, 0.75, height_frac])

        canvas_xz.draw()
        canvas_yz.draw()

        box_xz = ax_xz.get_window_extent()
        box_yz = ax_yz.get_window_extent()

        # Check ax_xz x-bounds match ax_main's shrunken image box
        self.assertAlmostEqual(box.x0, box_xz.x0, delta=2.0)
        self.assertAlmostEqual(box.x1, box_xz.x1, delta=2.0)

        # Check ax_yz y-bounds match ax_main's shrunken image box
        self.assertAlmostEqual(box.y0, box_yz.y0, delta=2.0)
        self.assertAlmostEqual(box.y1, box_yz.y1, delta=2.0)

if __name__ == '__main__':
    unittest.main()
