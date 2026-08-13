import unittest
import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class TestAdjacentProfileLayout(unittest.TestCase):
    def test_adjacent_profile_layout(self):
        root = tk.Tk()
        root.geometry("850x600")

        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        col1 = tk.Frame(main_frame)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        cursor_info = tk.LabelFrame(col1, text="Cursor")
        cursor_info.pack(fill=tk.X, pady=5)
        tk.Label(cursor_info, text="X: 1.234").pack()

        col2 = tk.Frame(main_frame)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        plot_frame = tk.Frame(col2)
        plot_frame.pack(fill=tk.BOTH, expand=True)

        fig_yz = plt.Figure(figsize=(1.2, 2.8))
        ax_yz = fig_yz.add_subplot(111)
        canvas_yz = FigureCanvasTkAgg(fig_yz, master=plot_frame)
        canvas_yz.get_tk_widget().pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))

        image_area_frame = tk.Frame(plot_frame)
        image_area_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        fig_main = plt.Figure(figsize=(3.6, 2.8))
        ax_main = fig_main.add_subplot(111)
        canvas_main = FigureCanvasTkAgg(fig_main, master=image_area_frame)
        canvas_main.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        fig_xz = plt.Figure(figsize=(3.6, 1.2))
        ax_xz = fig_xz.add_subplot(111)
        canvas_xz = FigureCanvasTkAgg(fig_xz, master=image_area_frame)
        canvas_xz.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.X, pady=(2, 0))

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

        main_widget_x = canvas_main.get_tk_widget().winfo_rootx()
        main_widget_y = canvas_main.get_tk_widget().winfo_rooty()

        screen_x_left = main_widget_x + box_main.x0
        screen_y_top = main_widget_y + (fig_h - box_main.y1)
        screen_y_bottom = main_widget_y + (fig_h - box_main.y0)

        # First position ax_xz
        ax_xz.set_position([left_frac, 0.10, width_frac, 0.82])
        canvas_xz.draw()
        root.update()

        box_xz_f = ax_xz.get_window_extent()
        main_bottom_actual = main_widget_y + (fig_h - box_main.y0)
        xz_top_actual = canvas_xz.get_tk_widget().winfo_rooty() + (canvas_xz.get_tk_widget().winfo_height() - box_xz_f.y1)
        gap_y = xz_top_actual - main_bottom_actual

        # Position ax_yz height AND match gap_x to gap_y!
        yz_widget = canvas_yz.get_tk_widget()
        yz_widget_x = yz_widget.winfo_rootx()
        yz_widget_w = yz_widget.winfo_width()
        yz_widget_y = yz_widget.winfo_rooty()
        yz_widget_h = yz_widget.winfo_height()

        yz_top_px = screen_y_top - yz_widget_y
        yz_bottom_px = screen_y_bottom - yz_widget_y

        bottom_frac_yz = (yz_widget_h - yz_bottom_px) / yz_widget_h
        height_frac_yz = (yz_bottom_px - yz_top_px) / yz_widget_h

        # Position right edge of ax_yz so gap_x equals gap_y!
        x1_target_px = screen_x_left - gap_y
        x1_target_frac = (x1_target_px - yz_widget_x) / yz_widget_w
        width_frac_yz = 0.80
        x0_yz = max(0.02, x1_target_frac - width_frac_yz)

        ax_yz.set_position([x0_yz, bottom_frac_yz, width_frac_yz, height_frac_yz])
        canvas_yz.draw()
        root.update()

        box_yz_f = ax_yz.get_window_extent()

        yz_right_actual = yz_widget.winfo_rootx() + box_yz_f.x1
        main_left_actual = main_widget_x + box_main.x0
        gap_x_final = main_left_actual - yz_right_actual
        gap_y_final = gap_y

        print(f"Horizontal gap (ax_yz to ax_main): {gap_x_final:.1f}px")
        print(f"Vertical gap   (ax_main to ax_xz): {gap_y_final:.1f}px")

        self.assertAlmostEqual(gap_x_final, gap_y_final, delta=2.0)
        root.destroy()

if __name__ == '__main__':
    unittest.main()
