import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

# --- Placeholder functions for missing modules ---
def zstack_buildlist():
    """Placeholder for building a file list."""
    print("Building Z-stack file list...")
    # Simulate returning a list of files and a stack
    files = [f"z_image_{i:03d}.tif" for i in range(10)]
    stack = np.random.rand(100, 100, 10)
    # Add a focus feature
    for i in range(10):
        val = 1 - abs(i - 5) / 5.0
        stack[40:60, 40:60, i] *= (1 + val)
    return files, stack

def zstack_align():
    """Placeholder for launching the alignment GUI."""
    print("Launching Z-stack alignment tool...")
    messagebox.showinfo("Align", "Alignment tool would be launched here.")

def zstack_save(s, filename):
    """Placeholder for saving data."""
    print(f"Saving data to {filename}")

def zstack_analyze():
    """
    GUI for Z-stack analysis.
    """
    # --- Initialize State ---
    ZSTACK_STATE.update({
        'filename_list': [], 'image_stack': None, 'roi': None,
        'spectrum': None, 'z_axis': None
    })

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Analysis")

    # --- Main Frames ---
    left_frame = tk.Frame(root)
    left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
    right_frame = tk.Frame(root)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    # --- Control Panel (Left) ---
    control_panel = tk.Frame(left_frame, relief=tk.RIDGE, borderwidth=2)
    control_panel.pack(pady=5)
    
    tk.Label(control_panel, text="File List").pack()
    listbox = tk.Listbox(control_panel, height=15)
    listbox.pack()

    # --- Plotting Area (Right) ---
    fig = plt.figure(figsize=(8, 6))
    gs = fig.add_gridspec(2, 1)
    ax_img = fig.add_subplot(gs[0, 0])
    ax_spec = fig.add_subplot(gs[1, 0])
    canvas = FigureCanvasTkAgg(fig, master=right_frame)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    roi_patch = Rectangle((0,0), 1, 1, facecolor='none', edgecolor='red', linewidth=2)
    ax_img.add_patch(roi_patch)

    def update_displays():
        """Update both image and spectrum plots."""
        # Update image
        sel = listbox.curselection()
        if sel:
            idx = sel[0]
            img_data = ZSTACK_STATE['image_stack'][:, :, idx]
            ax_img.clear()
            ax_img.imshow(img_data.T, origin='lower', cmap='gray')
            ax_img.add_patch(roi_patch) # Re-add patch after clearing
            ax_img.set_title(f"Image {idx}")
        
        # Update spectrum
        ax_spec.clear()
        if ZSTACK_STATE.get('spectrum') is not None:
            ax_spec.plot(ZSTACK_STATE['z_axis'], ZSTACK_STATE['spectrum'], 'o-')
        ax_spec.set_title("Through-Focus Spectrum")
        ax_spec.set_xlabel("Image Number (Z-axis)")
        ax_spec.set_ylabel("Mean ROI Intensity")
        ax_spec.grid(True)
        
        canvas.draw()

    listbox.bind('<<ListboxSelect>>', lambda e: update_displays())

    # --- GUI Functions ---
    def load_stack():
        files, stack = zstack_buildlist()
        if files and stack is not None:
            ZSTACK_STATE['filename_list'] = files
            ZSTACK_STATE['image_stack'] = stack
            ZSTACK_STATE['z_axis'] = np.arange(len(files))
            
            listbox.delete(0, tk.END)
            for f in files:
                listbox.insert(tk.END, os.path.basename(f))
            listbox.select_set(0)
            update_displays()

    def define_roi():
        if ZSTACK_STATE['image_stack'] is None: return
        messagebox.showinfo("Define ROI", "Click two opposite corners of the desired ROI on the image.")
        points = plt.ginput(2, timeout=-1)
        if len(points) == 2:
            x1, y1 = points[0]
            x2, y2 = points[1]
            ZSTACK_STATE['roi'] = [min(x1, x2), min(y1, y2), abs(x2-x1), abs(y2-y1)] # x, y, w, h
            roi_patch.set_bounds(*ZSTACK_STATE['roi'])
            calculate_spectrum()
            update_displays()

    def calculate_spectrum():
        stack = ZSTACK_STATE['image_stack']
        roi = ZSTACK_STATE['roi']
        if stack is None or roi is None: return
        
        x0, y0, w, h = map(int, roi)
        roi_data = stack[x0:x0+w, y0:y0+h, :]
        spectrum = np.mean(roi_data, axis=(0, 1))
        ZSTACK_STATE['spectrum'] = spectrum
        update_displays()

    def save_spectrum():
        if ZSTACK_STATE['spectrum'] is None: return
        filename = filedialog.asksaveasfilename(title="Save Spectrum", defaultextension=".dat")
        if filename:
            s = {'x': ZSTACK_STATE['z_axis'], 'd': ZSTACK_STATE['spectrum']}
            zstack_save(s, filename)

    # --- Add Buttons to Control Panel ---
    tk.Button(control_panel, text="Load Stack", command=load_stack).pack(fill=tk.X)
    tk.Button(control_panel, text="Define ROI", command=define_roi).pack(fill=tk.X)
    tk.Button(control_panel, text="Align Stack", command=zstack_align).pack(fill=tk.X)
    tk.Button(control_panel, text="Save Spectrum", command=save_spectrum).pack(fill=tk.X)
    tk.Button(control_panel, text="Exit", command=root.destroy).pack(fill=tk.X, pady=10)

    update_displays()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_analyze ---")
    print("Launching Z-Stack Analysis GUI...")
    zstack_analyze()
    print("\nTest complete.")
