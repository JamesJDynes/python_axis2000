import numpy as np
import os
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

def zstack_display():
    """
    GUI for displaying a Z-stack and its through-focus spectrum.
    """
    # --- Get Data from Global State ---
    image_stack = ZSTACK_STATE.get('image_stack')
    spectrum = ZSTACK_STATE.get('spectrum')
    z_axis = ZSTACK_STATE.get('z_axis')
    filename_list = ZSTACK_STATE.get('filename_list', [])

    if image_stack is None or spectrum is None:
        messagebox.showerror("Error", "No valid Z-stack and spectrum found in ZSTACK_STATE.")
        return

    nz = image_stack.shape[2]
    if z_axis is None:
        z_axis = np.arange(nz)

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Display")

    # --- Main Frames ---
    left_frame = tk.Frame(root)
    left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
    right_frame = tk.Frame(root)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    # --- Control Panel (Left) ---
    control_panel = tk.Frame(left_frame, relief=tk.RIDGE, borderwidth=2)
    control_panel.pack(pady=5)
    
    tk.Label(control_panel, text="Image List").pack()
    listbox = tk.Listbox(control_panel, height=20)
    listbox.pack()
    for f in filename_list:
        listbox.insert(tk.END, os.path.basename(f))
    listbox.select_set(0)

    # --- Plotting Area (Right) ---
    fig = plt.figure(figsize=(8, 6))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1])
    ax_img = fig.add_subplot(gs[0, 0])
    ax_spec = fig.add_subplot(gs[1, 0])
    canvas = FigureCanvasTkAgg(fig, master=right_frame)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    line_indicator = ax_spec.axvline(x=z_axis[0], color='r', linestyle='--')

    def update_image_display(index):
        """Updates the image display to show the selected frame."""
        img_data = image_stack[:, :, index]
        ax_img.clear()
        ax_img.imshow(img_data.T, origin='lower', cmap='gray')
        ax_img.set_title(f"Image {index}: {os.path.basename(filename_list[index])}")
        ax_img.axis('off')
        
        # Update spectrum indicator
        line_indicator.set_xdata([z_axis[index]])
        
        canvas.draw()

    def on_list_select(event):
        sel = listbox.curselection()
        if sel:
            update_image_display(sel[0])

    def on_plot_click(event):
        """Handle clicks on the spectrum plot to select an image."""
        if event.inaxes == ax_spec:
            x_val = event.xdata
            # Find the closest index in the z_axis
            idx = np.abs(z_axis - x_val).argmin()
            listbox.selection_clear(0, tk.END)
            listbox.select_set(idx)
            listbox.see(idx)
            update_image_display(idx)

    listbox.bind('<<ListboxSelect>>', on_list_select)
    fig.canvas.mpl_connect('button_press_event', on_plot_click)

    # --- Initial Plot ---
    def initial_plot():
        # Plot spectrum
        ax_spec.plot(z_axis, spectrum, 'o-')
        ax_spec.set_title("Through-Focus Spectrum")
        ax_spec.set_xlabel("Focus (or Image Index)")
        ax_spec.set_ylabel("Intensity")
        ax_spec.grid(True)
        
        # Display first image
        update_image_display(0)

    # --- Action Buttons ---
    tk.Button(control_panel, text="Exit", command=root.destroy).pack(fill=tk.X, pady=10)

    initial_plot()
    root.mainloop()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_display ---")

    # Setup dummy state
    nz = 15
    stack = np.random.rand(50, 50, nz)
    # Create a focus curve
    z = np.arange(nz)
    spec = 1 / (1 + ((z - 7)**2))
    
    # Add a feature that comes into focus
    for i in range(nz):
        val = spec[i]
        stack[20:30, 20:30, i] *= (1 + val * 2)

    ZSTACK_STATE['image_stack'] = stack
    ZSTACK_STATE['spectrum'] = spec
    ZSTACK_STATE['z_axis'] = z
    ZSTACK_STATE['filename_list'] = [f"focus_{i}.tif" for i in range(nz)]

    # Launch the GUI
    print("Launching Z-Stack Display GUI...")
    zstack_display()

    print("\nTest complete.")
