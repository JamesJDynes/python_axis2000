import unittest
import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class TestEqualGapSync(unittest.TestCase):
    def test_horizontal_and_vertical_gaps_equal(self):
        root = tk.Tk()
        root.geometry("800x600")

        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        col1 = tk.Frame(main_frame)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=0)

        # Container for canvas_yz expanding to col1 width
        yz_container = tk.Frame(col1)
        yz_container.pack(fill=tk.BOTH, expand=True)

        fig_yz = plt.Figure(figsize=(1.2, 2.8))
        ax_yz = fig_yz.add_subplot(111)
        canvas_yz = FigureCanvasTkAgg(fig_yz, master=yz_container)
        canvas_yz.get_tk_widget().pack(side=tk.RIGHT, fill=tk.Y)

        info_frame = tk.LabelFrame(col1, text="Info")
        info_frame.pack(fill=tk.X, pady=10)
        tk.Label(info_frame, text="Cursor X: 1.23456789").pack()

        col2 = tk.Frame(main_frame)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        image_area_frame = tk.Frame(col2)
        image_area_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        fig_main = plt.Figure(figsize=(3.6, 2.8))
        ax_main = fig_main.add_subplot(111)
        canvas_main = FigureCanvasTkAgg(fig_main, master=image_area_frame)
        canvas_main.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        fig_xz = plt.Figure(figsize=(3.6, 1.2))
        ax_xz = fig_xz.add_subplot(111)
        canvas_xz = FigureCanvasTkAgg(fig_xz, master=image_area_frame)
        canvas_xz.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.X, pady=0)

        d = np.random.rand(50, 50)
        ax_main.imshow(d, extent=[0, 10, 0, 10], aspect='equal')

        canvas_main.draw()
        canvas_xz.draw()
        canvas_yz.draw()
        root.update()

        box_main = ax_main.get_window_extent()
        fig_w = fig_main.bbox.width
        fig_h = fig_main.bbox.height

        left_frac = box_main.x0 / fig_w
        width_frac = box_main.width / fig_w

        ax_yz.set_position([0.08, 0.10, 0.84, 0.85])
        canvas_yz.draw()
        root.update()

        box_main_f = ax_main.get_window_extent()
        box_yz_f = ax_yz.get_window_extent()

        # Measure horizontal gap
        yz_right_px = canvas_yz.get_tk_widget().winfo_rootx() + box_yz_f.x1
        main_left_px = canvas_main.get_tk_widget().winfo_rootx() + box_main_f.x0
        gap_x_px = main_left_px - yz_right_px

        # Set ax_xz vertical position to match gap_x_px!
        main_bottom_px = canvas_main.get_tk_widget().winfo_rooty() + (fig_h - box_main_f.y0)
        xz_widget_y = canvas_xz.get_tk_widget().winfo_rooty()
        xz_widget_h = canvas_xz.get_tk_widget().winfo_height()

        xz_top_target_px = main_bottom_px + gap_x_px
        top_frac_xz = (xz_widget_y + xz_widget_h - xz_top_target_px) / xz_widget_h
        height_frac_xz = 0.80
        y0_xz = max(0.02, top_frac_xz - height_frac_xz)

        ax_xz.set_position([left_frac, y0_xz, width_frac, height_frac_xz])
        canvas_xz.draw()
        root.update()

        box_xz_f = ax_xz.get_window_extent()
        xz_top_actual_px = canvas_xz.get_tk_widget().winfo_rooty() + (canvas_xz.get_tk_widget().winfo_height() - box_xz_f.y1)
        gap_y_px = xz_top_actual_px - main_bottom_px

        print(f"Horizontal gap (ax_yz to ax_main): {gap_x_px:.1f}px")
        print(f"Vertical gap   (ax_main to ax_xz): {gap_y_px:.1f}px")

        self.assertAlmostEqual(gap_x_px, gap_y_px, delta=2.0)
        root.destroy()

if __name__ == '__main__':
    unittest.main()
