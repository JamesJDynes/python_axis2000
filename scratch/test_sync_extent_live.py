import unittest
import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from axis_com import AXIS_STATE
from axis_app_mixins_2 import AxisAppMixin2

class TestExtentLive(unittest.TestCase):
    def test_extent_shrinks_profile_axes(self):
        root = tk.Tk()
        root.withdraw()

        fig_main = plt.Figure(figsize=(3.6, 2.8))
        ax_main = fig_main.add_subplot(111)
        canvas_main = FigureCanvasTkAgg(fig_main, master=root)

        fig_xz = plt.Figure(figsize=(3.6, 0.55))
        ax_xz = fig_xz.add_subplot(111)
        canvas_xz = FigureCanvasTkAgg(fig_xz, master=root)

        fig_yz = plt.Figure(figsize=(1.2, 2.8))
        ax_yz = fig_yz.add_subplot(111)
        canvas_yz = FigureCanvasTkAgg(fig_yz, master=root)

        # Plot 2D image with equal aspect ratio
        d = np.random.rand(50, 50)
        ax_main.imshow(d, extent=[0, 10, 0, 10], aspect='equal')
        
        # Synchronous draw to compute box
        canvas_main.draw()
        root.update_idletasks()

        box = ax_main.get_window_extent()
        fig_w = fig_main.bbox.width
        fig_h = fig_main.bbox.height

        left_frac = box.x0 / fig_w
        width_frac = box.width / fig_w
        bottom_frac = box.y0 / fig_h
        height_frac = box.height / fig_h

        ax_xz.set_position([left_frac, 0.05, width_frac, 0.90])
        ax_yz.set_position([0.05, bottom_frac, 0.90, height_frac])

        canvas_xz.draw()
        canvas_yz.draw()

        box_xz = ax_xz.get_window_extent()
        box_yz = ax_yz.get_window_extent()

        print(f"Main image box: x0={box.x0:.1f}, x1={box.x1:.1f}, width={box.width:.1f}")
        print(f"X-profile box:  x0={box_xz.x0:.1f}, x1={box_xz.x1:.1f}, width={box_xz.width:.1f}")
        print(f"Y-profile box:  y0={box_yz.y0:.1f}, y1={box_yz.y1:.1f}, height={box_yz.height:.1f}")

        self.assertAlmostEqual(box.x0, box_xz.x0, delta=2.0)
        self.assertAlmostEqual(box.x1, box_xz.x1, delta=2.0)
        self.assertAlmostEqual(box.y0, box_yz.y0, delta=2.0)
        self.assertAlmostEqual(box.y1, box_yz.y1, delta=2.0)

        root.destroy()

if __name__ == '__main__':
    unittest.main()
