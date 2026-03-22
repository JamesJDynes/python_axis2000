import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

# --- Placeholder functions for missing modules ---
def zstack_buildlist():
    """Placeholder for building a file list and loading a stack."""
    print("Building Z-stack file list...")
    nz = 21
    z = np.arange(nz)
    spec = 1 / (1 + ((z - 10)**2) / 5)
    stack = np.zeros((100, 100, nz))
    for i in range(nz):
        val = spec[i]
        stack[40:60, 40:60, i] = val * 255
    return [f"z_{i}.tif" for i in range(nz)], stack

def spc_save(s, file=None):
    """Placeholder for saving a spectrum."""
    print(f"Saving spectrum '{s['dl']}' to {file}")

def zstack_spectra():
    """
    GUI for extracting and analyzing multiple spectra from a Z-stack.
    """
    # --- State ---
    state = {
        'image_stack': None,
        'z_axis': None,
        'rois': [], # List of [x1, y1, x2, y2]
        'spectra': [] # List of spectrum arrays
    }

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Spectra Extractor")

    # --- Matplotlib Figure ---
    fig, ax = plt.subplots()
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def update_plot():
        ax.clear()
        colors = plt.cm.jet(np.linspace(0, 1, len(state['spectra'])))
        for i, spec in enumerate(state['spectra']):
            ax.plot(state['z_axis'], spec, 'o-', label=f'ROI {i+1}', color=colors[i])
        
        ax.legend()
        ax.grid(True)
        ax.set_xlabel("Focus (or Image Index)")
        ax.set_ylabel("Mean ROI Intensity")
        ax.set_title("Through-Focus Spectra")
        canvas.draw()

    # --- GUI Functions ---
    def load_stack():
        files, stack = zstack_buildlist()
        if stack is not None:
            state['image_stack'] = stack
            state['z_axis'] = np.arange(stack.shape[2])
            state['rois'] = []
            state['spectra'] = []
            messagebox.showinfo("Success", f"Loaded stack with {stack.shape[2]} images.")
            update_plot()

    def add_roi():
        if state['image_stack'] is None: return
        roi_str = simpledialog.askstring("Define ROI", "Enter ROI as x1,y1,x2,y2:")
        if roi_str:
            try:
                x1, y1, x2, y2 = map(int, roi_str.split(','))
                state['rois'].append([x1, y1, x2, y2])
                calculate_spectrum(len(state['rois']) - 1)
            except ValueError:
                messagebox.showerror("Error", "Invalid ROI format.")

    def calculate_spectrum(roi_index):
        stack = state['image_stack']
        roi = state['rois'][roi_index]
        
        x1, y1, x2, y2 = roi
        roi_data = stack[x1:x2, y1:y2, :]
        spectrum = np.mean(roi_data, axis=(0, 1))
        
        if roi_index < len(state['spectra']):
            state['spectra'][roi_index] = spectrum
        else:
            state['spectra'].append(spectrum)
            
        update_plot()

    def save_all_spectra():
        if not state['spectra']: return
        filename = filedialog.asksaveasfilename(title="Save All Spectra", defaultextension=".txt")
        if filename:
            # Create a header
            header = "Z-axis " + " ".join([f"ROI_{i+1}" for i in range(len(state['spectra']))])
            # Stack z_axis and all spectra horizontally
            data_to_save = np.vstack([state['z_axis']] + state['spectra']).T
            np.savetxt(filename, data_to_save, header=header, fmt='%.6g')
            messagebox.showinfo("Success", f"All spectra saved to {filename}")

    # --- Control Frame ---
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    tk.Button(control_frame, text="Load Stack", command=load_stack).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Add ROI", command=add_roi).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Save All Spectra", command=save_all_spectra).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Exit", command=root.destroy).pack(side=tk.RIGHT)

    update_plot()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_spectra ---")
    print("Launching Z-Stack Spectra GUI...")
    zstack_spectra()
    print("\nTest complete.")
