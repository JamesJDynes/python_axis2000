import numpy as np
import tkinter as tk
from tkinter import messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy.ndimage import laplace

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

def zstack_profile():
    """
    GUI for analyzing the focus profile of a Z-stack.
    """
    # --- State ---
    state = {
        'image_stack': None,
        'z_axis': None,
        'roi': None,
        'profile': None,
        'metric': 'Std Dev'
    }

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Profile")

    # --- Matplotlib Figure ---
    fig, ax = plt.subplots()
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    def update_plot():
        ax.clear()
        if state['profile'] is not None:
            ax.plot(state['z_axis'], state['profile'], 'o-')
        ax.set_title(f"Focus Profile ({state['metric']})")
        ax.set_xlabel("Image Number (Z-axis)")
        ax.set_ylabel(f"Metric Value ({state['metric']})")
        ax.grid(True)
        canvas.draw()

    # --- GUI Functions ---
    def load_stack():
        files, stack = zstack_buildlist()
        if stack is not None:
            state['image_stack'] = stack
            state['z_axis'] = np.arange(stack.shape[2])
            messagebox.showinfo("Success", f"Loaded stack with {stack.shape[2]} images.")
            # Set a default full-image ROI
            state['roi'] = [0, 0, stack.shape[0], stack.shape[1]]
            calculate_profile()

    def define_roi():
        if state['image_stack'] is None: return
        roi_str = simpledialog.askstring("Define ROI", "Enter ROI as x1,y1,x2,y2:", initialvalue="40,40,60,60")
        if roi_str:
            try:
                x1, y1, x2, y2 = map(int, roi_str.split(','))
                state['roi'] = [x1, y1, x2, y2]
                calculate_profile()
            except ValueError:
                messagebox.showerror("Error", "Invalid ROI format.")

    def calculate_profile(*args):
        stack = state['image_stack']
        roi = state['roi']
        metric = metric_var.get()
        state['metric'] = metric
        
        if stack is None or roi is None:
            return

        x1, y1, x2, y2 = roi
        nz = stack.shape[2]
        profile = np.zeros(nz)

        for i in range(nz):
            roi_data = stack[x1:x2, y1:y2, i]
            
            if metric == 'Std Dev':
                profile[i] = np.std(roi_data)
            elif metric == 'Laplacian Var':
                # Variance of the Laplacian is a good focus measure
                profile[i] = laplace(roi_data).var()
        
        state['profile'] = profile
        update_plot()

    # --- Control Frame ---
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    tk.Button(control_frame, text="Load Stack", command=load_stack).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Define ROI", command=define_roi).pack(side=tk.LEFT)
    
    # Metric selection
    tk.Label(control_frame, text="Metric:").pack(side=tk.LEFT, padx=(10, 0))
    metric_var = tk.StringVar(value=state['metric'])
    metric_options = ["Std Dev", "Laplacian Var"]
    metric_menu = tk.OptionMenu(control_frame, metric_var, *metric_options, command=calculate_profile)
    metric_menu.pack(side=tk.LEFT)
    
    tk.Button(control_frame, text="Exit", command=root.destroy).pack(side=tk.RIGHT)

    update_plot()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_profile ---")
    print("Launching Z-Stack Profile GUI...")
    zstack_profile()
    print("\nTest complete.")
