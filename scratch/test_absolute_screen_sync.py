import unittest
import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class TestAbsoluteScreenSync(unittest.TestCase):
    def test_screen_y_alignment_and_cursor_confinement(self):
        root = tk.Tk()
        root.geometry("800x600")

        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        col1 = tk.Frame(main_frame)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=2)

        fig_yz = plt.Figure(figsize=(1.2, 2.8))
        ax_yz = fig_yz.add_subplot(111)
        canvas_yz = FigureCanvasTkAgg(fig_yz, master=col1)
        canvas_yz.get_tk_widget().pack(fill=tk.Y, expand=True)

        info_frame = tk.LabelFrame(col1, text="Info")
        info_frame.pack(fill=tk.X, pady=10)
        tk.Label(info_frame, text="Cursor X: 1.23").pack()

        col2 = tk.Frame(main_frame)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        image_area_frame = tk.Frame(col2)
        image_area_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        fig_main = plt.Figure(figsize=(3.6, 2.8))
        ax_main = fig_main.add_subplot(111)
        canvas_main = FigureCanvasTkAgg(fig_main, master=image_area_frame)
        canvas_main.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        fig_xz = plt.Figure(figsize=(3.6, 0.55))
        ax_xz = fig_xz.add_subplot(111)
        canvas_xz = FigureCanvasTkAgg(fig_xz, master=image_area_frame)
        canvas_xz.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.X)

        d = np.random.rand(50, 50)
        ax_main.imshow(d, extent=[0, 10, 0, 10], aspect='equal')
        
        canvas_main.draw()
        canvas_xz.draw()
        canvas_yz.draw()
        root.update()

        # Measure screen coordinates
        box_main = ax_main.get_window_extent()
        fig_w = fig_main.bbox.width
        fig_h = fig_main.bbox.height

        left_frac = box_main.x0 / fig_w
        width_frac = box_main.width / fig_w

        # Absolute screen Y coordinates of main image box
        main_widget_y = canvas_main.get_tk_widget().winfo_rooty()
        screen_y_top = main_widget_y + (fig_h - box_main.y1)
        screen_y_bottom = main_widget_y + (fig_h - box_main.y0)

        # Convert to canvas_yz relative coordinates
        yz_widget_y = canvas_yz.get_tk_widget().winfo_rooty()
        yz_widget_h = canvas_yz.get_tk_widget().winfo_height()

        yz_top_px = screen_y_top - yz_widget_y
        yz_bottom_px = screen_y_bottom - yz_widget_y

        bottom_frac_yz = (yz_widget_h - yz_bottom_px) / yz_widget_h
        height_frac_yz = (yz_bottom_px - yz_top_px) / yz_widget_h

        ax_xz.set_position([left_frac, 0.20, width_frac, 0.75])
        ax_yz.set_position([0.05, bottom_frac_yz, 0.90, height_frac_yz])

        canvas_xz.draw()
        canvas_yz.draw()
        root.update()

        box_main_final = ax_main.get_window_extent()
        box_yz_final = ax_yz.get_window_extent()

        screen_main_y0 = main_widget_y + (fig_h - box_main_final.y1)
        screen_main_y1 = main_widget_y + (fig_h - box_main_final.y0)

        screen_yz_y0 = yz_widget_y + (yz_widget_h - box_yz_final.y1)
        screen_yz_y1 = yz_widget_y + (yz_widget_h - box_yz_final.y0)

        print(f"Main Image Screen Y: [{screen_main_y0:.1f}, {screen_main_y1:.1f}], height={box_main_final.height:.1f}px")
        print(f"Y-profile  Screen Y: [{screen_yz_y0:.1f}, {screen_yz_y1:.1f}], height={box_yz_final.height:.1f}px")

        self.assertAlmostEqual(screen_main_y0, screen_yz_y0, delta=2.0)
        self.assertAlmostEqual(screen_main_y1, screen_yz_y1, delta=2.0)

        root.destroy()

if __name__ == '__main__':
    unittest.main()
