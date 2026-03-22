import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os

# --- Global State ---
XAS_STATE = {
    'x': None,
    'y': None,
    'pre_x1': None, 'pre_x2': None,
    'post_x1': None, 'post_x2': None,
    'y_bg_sub': None,
    'y_norm': None,
    'current_display': 'Original' # Tracks what is being shown
}

# --- Placeholder functions ---
def spc_load(file=None, **kwargs):
    """Placeholder for loading spectrum."""
    print(f"Loading spectrum from: {file}")
    x = np.linspace(280, 300, 200)
    pre_edge = 0.1 * (x - 280) + 10
    edge = 10 * (1 / (1 + np.exp(-(x - 285) * 2)))
    post_edge = (x - 286) * 0.05
    y = pre_edge + edge + post_edge
    return {'x': x, 'd': y, 'dl': os.path.basename(file)}

def spc_save(s, file=None):
    """Placeholder for saving spectrum."""
    print(f"Saving spectrum '{s['dl']}' to {file}")

def find_idx(x_array, x_val):
    """Finds the index of the closest value in an array."""
    if x_array is None: return None
    return np.abs(x_array - x_val).argmin()

def xas2():
    """
    GUI for X-ray Absorption Spectra (XAS) processing, with save functionality.
    """
    # --- GUI Setup ---
    root = tk.Tk()
    root.title("XAS Processing v2")

    # --- Matplotlib Figure ---
    fig, ax = plt.subplots()
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    def update_plot():
        """Redraws the plot with current data and regions."""
        ax.clear()
        if XAS_STATE['x'] is not None:
            ax.plot(XAS_STATE['x'], XAS_STATE['y'], label='Original')
            if XAS_STATE['y_bg_sub'] is not None:
                ax.plot(XAS_STATE['x'], XAS_STATE['y_bg_sub'], label='BG Subtracted')
            if XAS_STATE['y_norm'] is not None:
                ax.plot(XAS_STATE['x'], XAS_STATE['y_norm'], label='Normalized')

            if XAS_STATE['pre_x1']: ax.axvline(XAS_STATE['pre_x1'], color='r', linestyle='--')
            if XAS_STATE['pre_x2']: ax.axvline(XAS_STATE['pre_x2'], color='r', linestyle='--')
            if XAS_STATE['post_x1']: ax.axvline(XAS_STATE['post_x1'], color='g', linestyle='--')
            if XAS_STATE['post_x2']: ax.axvline(XAS_STATE['post_x2'], color='g', linestyle='--')
        
        ax.legend()
        ax.grid(True)
        canvas.draw()

    # --- GUI Functions ---
    def load_data():
        file = filedialog.askopenfilename(title="Select Spectrum File")
        if not file: return
        
        data = spc_load(file=file)
        if data:
            XAS_STATE.update({
                'x': data['x'], 'y': data['d'], 'dl': data['dl'],
                'y_bg_sub': None, 'y_norm': None, 'current_display': 'Original'
            })
            update_plot()

    def define_pre_edge():
        messagebox.showinfo("Define Pre-edge", "Click two points on the plot to define the pre-edge region.")
        points = plt.ginput(2, timeout=-1)
        if len(points) == 2:
            XAS_STATE['pre_x1'] = min(points[0][0], points[1][0])
            XAS_STATE['pre_x2'] = max(points[0][0], points[1][0])
            update_plot()

    def define_post_edge():
        messagebox.showinfo("Define Post-edge", "Click two points on the plot to define the post-edge region.")
        points = plt.ginput(2, timeout=-1)
        if len(points) == 2:
            XAS_STATE['post_x1'] = min(points[0][0], points[1][0])
            XAS_STATE['post_x2'] = max(points[0][0], points[1][0])
            update_plot()

    def subtract_background():
        if not all([XAS_STATE['pre_x1'], XAS_STATE['pre_x2']]):
            messagebox.showerror("Error", "Please define the pre-edge region first.")
            return
            
        x, y = XAS_STATE['x'], XAS_STATE['y']
        idx1, idx2 = find_idx(x, XAS_STATE['pre_x1']), find_idx(x, XAS_STATE['pre_x2'])
        
        pre_x, pre_y = x[idx1:idx2+1], y[idx1:idx2+1]
        coeffs = np.polyfit(pre_x, pre_y, 1)
        background = np.polyval(coeffs, x)
        
        XAS_STATE['y_bg_sub'] = y - background
        XAS_STATE['current_display'] = 'BG Subtracted'
        update_plot()

    def normalize_spectrum():
        if XAS_STATE['y_bg_sub'] is None:
            messagebox.showerror("Error", "Please subtract background first.")
            return
        if not all([XAS_STATE['post_x1'], XAS_STATE['post_x2']]):
            messagebox.showerror("Error", "Please define the post-edge region first.")
            return

        x, y = XAS_STATE['x'], XAS_STATE['y_bg_sub']
        idx1, idx2 = find_idx(x, XAS_STATE['post_x1']), find_idx(x, XAS_STATE['post_x2'])
        
        post_edge_avg = np.mean(y[idx1:idx2+1])
        
        XAS_STATE['y_norm'] = y / post_edge_avg if post_edge_avg != 0 else y
        XAS_STATE['current_display'] = 'Normalized'
        update_plot()

    def save_data():
        current_display = XAS_STATE['current_display']
        y_data = None
        if current_display == 'Original':
            y_data = XAS_STATE['y']
        elif current_display == 'BG Subtracted':
            y_data = XAS_STATE['y_bg_sub']
        elif current_display == 'Normalized':
            y_data = XAS_STATE['y_norm']
        
        if y_data is None:
            messagebox.showerror("Error", "No data to save.")
            return
            
        s_to_save = {
            't': '1d',
            'x': XAS_STATE['x'],
            'd': y_data,
            'dl': f"{XAS_STATE.get('dl', 'spectrum')} ({current_display})"
        }
        
        file = filedialog.asksaveasfilename(title="Save Spectrum", defaultextension=".spc")
        if file:
            spc_save(s_to_save, file=file)

    # --- Control Frame ---
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    tk.Button(control_frame, text="Load", command=load_data).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Pre-edge", command=define_pre_edge).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Post-edge", command=define_post_edge).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Subtract BG", command=subtract_background).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Normalize", command=normalize_spectrum).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Save", command=save_data).pack(side=tk.LEFT, padx=10)
    tk.Button(control_frame, text="Exit", command=root.destroy).pack(side=tk.RIGHT)

    update_plot()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing xas2 ---")
    print("Launching XAS GUI v2...")
    xas2()
    print("\nTest complete.")
