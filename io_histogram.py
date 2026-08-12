# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.widgets import RectangleSelector
from ax_histogram import ax_histogram

class IoHistogramGUI(tk.Toplevel):
    def __init__(self, parent, image_stack, energies=None, callback=None):
        super().__init__(parent)
        self.parent = parent
        self.image_stack = image_stack
        self.energies = energies
        self.callback = callback # Function to return the mask
        
        self.title("Io Histogram Selection")
        self.geometry("900x800")
        
        # Calculate Average Flux Map (Average over energy)
        self.avg_flux = np.mean(self.image_stack, axis=2)
        
        # Handle energies fallback
        if self.energies is None or len(self.energies) != self.image_stack.shape[2]:
             self.energies = np.arange(self.image_stack.shape[2])
             
        self.mask_range = None # (min_flux, max_flux)
        
        self.setup_ui()
        self.plot_histogram()

    def setup_ui(self):
        self.main_frame = tk.Frame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Top Controls Frame
        self.top_control_frame = tk.Frame(self.main_frame)
        self.top_control_frame.pack(side=tk.TOP, fill=tk.X, pady=5, padx=10)

        # Select Range info
        self.info_label = tk.Label(self.top_control_frame, text="Use red rectangle to select average flux range (kHz)", font=("Arial", 10, "italic"))
        self.info_label.pack(side=tk.TOP, anchor='w')

        # Control Row (Buttons and Range)
        self.row_frame = tk.Frame(self.top_control_frame)
        self.row_frame.pack(side=tk.TOP, fill=tk.X, pady=5)

        self.range_label = tk.Label(self.row_frame, text="Selected Range: None", font=("Arial", 10, "bold"))
        self.range_label.pack(side=tk.LEFT)

        self.btn_accept = tk.Button(self.row_frame, text="Accept", command=self.on_accept, state=tk.DISABLED, bg='lightgreen', width=12)
        self.btn_accept.pack(side=tk.RIGHT, padx=5)

        self.btn_dismiss = tk.Button(self.row_frame, text="Dismiss", command=self.destroy, width=12)
        self.btn_dismiss.pack(side=tk.RIGHT, padx=5)

        # Plot Frame: Two subplots (Histogram and Spectrum)
        self.plot_frame = tk.Frame(self.main_frame)
        self.plot_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.fig, (self.ax_hist, self.ax_spec) = plt.subplots(2, 1, figsize=(8, 7))
        self.fig.tight_layout(pad=3.0)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.draw()

        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Rectangle Selector on Histogram
        self.rect_selector = RectangleSelector(
            self.ax_hist, self.on_select,
            useblit=True,
            button=[1], minspanx=0.1, minspany=0.1,
            spancoords='data', interactive=True,
            props=dict(facecolor='red', edgecolor='black', alpha=0.3, fill=True)
        )

        # Initializing Spectrum Plot
        self.ax_spec.set_title("Average Selection Spectrum")
        self.ax_spec.set_xlabel("Energy (eV)")
        self.ax_spec.set_ylabel("Intensity")
        self.ax_spec.grid(True, alpha=0.3)

    def plot_histogram(self):
        data_flat = self.avg_flux.flatten()
        data_flat = data_flat[~np.isnan(data_flat)]
        
        hist_data = ax_histogram(data_flat, n_bins=100)
        bin_centers = hist_data[0, :]
        counts = hist_data[1, :]
        
        total_pixels = len(data_flat)
        percent_pixels = (counts / total_pixels) * 100.0
        
        self.ax_hist.bar(bin_centers, percent_pixels, width=(bin_centers[1]-bin_centers[0]) if len(bin_centers)>1 else 1.0, color='skyblue', edgecolor='navy', alpha=0.7)
        self.ax_hist.set_xlabel("Average Flux (kHz)")
        self.ax_hist.set_ylabel("% Pixels")
        self.ax_hist.set_title("Intensity Distribution (Average over Energy)")
        self.ax_hist.grid(True, alpha=0.3)
        self.canvas.draw()

    def on_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata
        x2, y2 = erelease.xdata, erelease.ydata
        
        flux_min = min(x1, x2)
        flux_max = max(x1, x2)
        
        self.mask_range = (flux_min, flux_max)
        self.range_label.config(text=f"Selected Range: {flux_min:.2f} to {flux_max:.2f} kHz")
        self.btn_accept.config(state=tk.NORMAL)
        
        # --- Update Spectrum Plot ---
        mask = (self.avg_flux >= flux_min) & (self.avg_flux <= flux_max)
        if np.any(mask):
             avg_spec = np.mean(self.image_stack[mask, :], axis=0)
             self.ax_spec.clear()
             self.ax_spec.plot(self.energies, avg_spec, color='maroon')
             self.ax_spec.set_title(f"Average Spectrum ({np.sum(mask)} pixels)")
             self.ax_spec.set_xlabel("Energy (eV)")
             self.ax_spec.set_ylabel("Intensity")
             self.ax_spec.grid(True, alpha=0.3)
        else:
             self.ax_spec.clear()
             self.ax_spec.text(0.5, 0.5, "No data selected", ha='center', va='center')
             
        self.canvas.draw_idle()

    def on_accept(self):
        if self.mask_range:
            f_min, f_max = self.mask_range
            mask = (self.avg_flux >= f_min) & (self.avg_flux <= f_max)
            self.callback(mask)
            self.destroy()

if __name__ == "__main__":
    # Test
    def dummy_callback(mask):
        print(f"Mask accepted. Number of pixels selected: {np.sum(mask)}")
        
    root = tk.Tk()
    root.withdraw()
    test_stack = np.random.normal(loc=50, scale=10, size=(100, 100, 5))
    gui = IoHistogramGUI(root, test_stack, dummy_callback)
    root.mainloop()
