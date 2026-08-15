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

import tkinter as tk
from tkinter import messagebox, ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector
import copy

class CleanFTDialog(tk.Toplevel):
    def __init__(self, parent, data_struct, apply_callback):
        super().__init__(parent)
        self.title("Clean FT - Fourier Filtering")
        self.geometry("1000x700")
        self.data_struct = data_struct
        self.apply_callback = apply_callback
        
        # Prepare Data
        self.raw_img = data_struct['d'].astype(np.float32)
        # Handle NaNs
        if np.any(np.isnan(self.raw_img)):
            self.raw_img[np.isnan(self.raw_img)] = np.nanmean(self.raw_img)
        
        self.nx, self.ny = self.raw_img.shape
        # Use np.fft.fft2 and shift
        self.fft_data = np.fft.fftshift(np.fft.fft2(self.raw_img))
        self.mask = np.ones_like(self.fft_data, dtype=bool)
        self.history = [] # For Undo
        
        self.create_widgets()
        self.update_plots()

    def create_widgets(self):
        # Top info
        # Top info - Made more visible
        tk.Label(self, text="Clean FT: Click to remove a point OR Drag a rectangle to remove an area.", 
                 font=("Arial", 12, "bold"), fg="#D32F2F", bg="#FFEBEE").pack(pady=10, fill=tk.X)
        
        # Main Layout
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.fig = plt.Figure(figsize=(10, 5))
        self.ax_fft = self.fig.add_subplot(121)
        self.ax_img = self.fig.add_subplot(122)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=main_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.canvas.mpl_connect('button_press_event', self.on_click)
        
        # Initialize Rectangle Selector
        self.selector = RectangleSelector(self.ax_fft, self.on_select,
                                          useblit=True,
                                          button=[1],  # Left mouse button
                                          minspanx=5, minspany=5,
                                          spancoords='pixels',
                                          interactive=True)
        
        # Bottom Controls
        ctrl_frame = tk.Frame(self, pady=10)
        ctrl_frame.pack(fill=tk.X)
        
        tk.Button(ctrl_frame, text="Undo Last", command=self.undo, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl_frame, text="Reset All", command=self.reset_mask, width=12).pack(side=tk.LEFT, padx=5)
        from ax_help import open_help
        tk.Button(ctrl_frame, text="? Help / Guide", command=lambda: open_help("filters_and_smoothing.md", "fourier-transform-clean-ft"), bg="#e1f5fe", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
        
        tk.Button(ctrl_frame, text="Apply & Save to Buf 0", command=self.apply, 
                  bg="#c8e6c9", font=("Arial", 10, "bold"), width=25).pack(side=tk.RIGHT, padx=20)
        
        tk.Button(ctrl_frame, text="Cancel", command=self.destroy, width=10).pack(side=tk.RIGHT, padx=5)

    def update_plots(self):
        # 1. FFT Log Magnitude
        # Shifted magnitude for display
        magnitude = np.log10(np.abs(self.fft_data) + 1e-10)
        magnitude_masked = magnitude.copy()
        magnitude_masked[~self.mask] = np.min(magnitude)
        
        self.ax_fft.clear()
        self.ax_fft.imshow(magnitude_masked, cmap='viridis', origin='lower')
        self.ax_fft.set_title("Log Power Spectrum")
        self.ax_fft.axis('off')
        
        # 2. Reconstructed Image
        cleaned_fft = self.fft_data * self.mask
        # Inverse Shift and IFFT
        cleaned_img = np.fft.ifft2(np.fft.ifftshift(cleaned_fft)).real
        
        self.ax_img.clear()
        # Note: image data is typically (nx, ny) and plotted as T
        self.ax_img.imshow(cleaned_img.T, cmap='gray', origin='lower', aspect='equal')
        self.ax_img.set_title("Cleaned Image Preview")
        self.ax_img.axis('off')
        
        self.canvas.draw()
        self.current_img = cleaned_img

    def on_select(self, eclick, erelease):
        if not eclick.inaxes or not erelease.inaxes: return
        if eclick.inaxes != self.ax_fft: return
        
        # Get coordinates in the FFT array
        x1, y1 = eclick.xdata, eclick.ydata
        x2, y2 = erelease.xdata, erelease.ydata
        
        # Sort and convert to indices
        ix1, ix2 = sorted([int(round(x1)), int(round(x2))])
        iy1, iy2 = sorted([int(round(y1)), int(round(y2))])
        
        # Clip to bounds
        ix1, ix2 = max(0, ix1), min(self.ny - 1, ix2)
        iy1, iy2 = max(0, iy1), min(self.nx - 1, iy2)
        
        # Mask the selected region
        self.history.append(self.mask.copy())
        self.mask[iy1:iy2+1, ix1:ix2+1] = False
        
        # Symmetrize (Hermitian symmetry for real images)
        cy, cx = self.nx // 2, self.ny // 2
        sy1, sy2 = 2*cy - iy2, 2*cy - iy1
        sx1, sx2 = 2*cx - ix2, 2*cx - ix1
        
        # Clip symmetric region
        sy1, sy2 = max(0, sy1), min(self.nx - 1, sy2)
        sx1, sx2 = max(0, sx1), min(self.ny - 1, sx2)
        
        self.mask[sy1:sy2+1, sx1:sx2+1] = False
        
        self.update_plots()

    def on_click(self, event):
        if event.inaxes != self.ax_fft:
            return
        
        # Save state for undo
        self.history.append(self.mask.copy())
        
        # Get coordinates in the FFT array (row, col)
        iy, ix = int(round(event.ydata)), int(round(event.xdata))
        
        # Mask a small region
        r = 3
        # Ensure we stay in bounds
        y_grid, x_grid = np.ogrid[0:self.nx, 0:self.ny]
        dist_sq = (x_grid - ix)**2 + (y_grid - iy)**2
        self.mask[dist_sq <= r*r] = False
        
        # Symmetrize (Hermitian symmetry for real images)
        # In shifted FFT, center is at (nx//2, ny//2)
        cy, cx = self.nx // 2, self.ny // 2
        dy, dx = iy - cy, ix - cx
        iy_sym, ix_sym = cy - dy, cx - dx
        
        dist_sq_sym = (x_grid - ix_sym)**2 + (y_grid - iy_sym)**2
        self.mask[dist_sq_sym <= r*r] = False
        
        self.update_plots()

    def undo(self):
        if self.history:
            self.mask = self.history.pop()
            self.update_plots()
        else:
            messagebox.showinfo("Undo", "Nothing to undo.")

    def reset_mask(self):
        if messagebox.askyesno("Reset", "Remove all filters and start over?"):
            self.history.append(self.mask.copy())
            self.mask = np.ones_like(self.fft_data, dtype=bool)
            self.update_plots()

    def apply(self):
        self.apply_callback(self.current_img)
        self.destroy()
