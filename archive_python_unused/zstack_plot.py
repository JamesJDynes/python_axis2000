import numpy as np
import tkinter as tk
from tkinter import messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Placeholder for common blocks or global state
try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

# --- Placeholder functions for missing modules ---
def tri_fit(x, y):
    """Placeholder for fitting a parabola to 3 points."""
    print(f"Fitting parabola to x={x}, y={y}")
    # In a real implementation, this would return fit coeffs and peak position
    # For now, just return the x-value of the max y
    if len(x) > 0:
        return [0,0,0], x[np.argmax(y)]
    return [0,0,0], 0

def zstack_plot():
    """
    GUI for plotting and analyzing Z-stack data.
    """
    # --- Get Data from Global State ---
    image_stack = ZSTACK_STATE.get('image_stack')
    if image_stack is None or image_stack.ndim != 3:
        messagebox.showerror("Error", "No valid 3D image stack found in ZSTACK_STATE.")
        return

    nz = image_stack.shape[2]
    z_axis = ZSTACK_STATE.get('z_axis', np.arange(nz))

    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Plot")

    # --- Matplotlib Figure ---
    fig, ax = plt.subplots()
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    def update_plot():
        ax.clear()
        spectrum = ZSTACK_STATE.get('spectrum')
        if spectrum is not None:
            ax.plot(z_axis, spectrum, 'o-', label='Through-Focus Spectrum')
        
        # Plot fit result if available
        fit_peak = ZSTACK_STATE.get('fit_peak')
        if fit_peak is not None:
            ax.axvline(fit_peak, color='r', linestyle='--', label=f'Best Focus: {fit_peak:.2f}')
        
        ax.legend()
        ax.grid(True)
        ax.set_xlabel("Focus (or Image Index)")
        ax.set_ylabel("Mean ROI Intensity")
        canvas.draw()

    # --- GUI Functions ---
    def define_roi():
        # In a real app, this would interact with an image window.
        # Here, we'll just use a dialog to get ROI coordinates.
        roi_str = simpledialog.askstring("Define ROI", "Enter ROI as x1,y1,x2,y2:", initialvalue="40,40,60,60")
        if roi_str:
            try:
                x1, y1, x2, y2 = map(int, roi_str.split(','))
                ZSTACK_STATE['roi'] = [x1, y1, x2, y2]
                calculate_spectrum()
            except ValueError:
                messagebox.showerror("Error", "Invalid ROI format.")

    def calculate_spectrum():
        roi = ZSTACK_STATE.get('roi')
        if roi is None: return
        
        x1, y1, x2, y2 = roi
        roi_data = image_stack[x1:x2, y1:y2, :]
        spectrum = np.mean(roi_data, axis=(0, 1))
        ZSTACK_STATE['spectrum'] = spectrum
        ZSTACK_STATE['fit_peak'] = None # Clear old fit
        update_plot()

    def fit_focus():
        spectrum = ZSTACK_STATE.get('spectrum')
        if spectrum is None:
            messagebox.showerror("Error", "No spectrum to fit. Please define ROI first.")
            return

        # Find the max point and its neighbors
        max_idx = np.argmax(spectrum)
        
        if max_idx == 0 or max_idx == len(spectrum) - 1:
            messagebox.showwarning("Warning", "Max intensity is at the edge. Fit may be inaccurate.")
            # Use the max point as the "fit"
            fit_peak = z_axis[max_idx]
        else:
            # Get the 3 points for the fit
            x_fit = z_axis[max_idx-1 : max_idx+2]
            y_fit = spectrum[max_idx-1 : max_idx+2]
            
            # Call the fitting function
            fit_coeffs, fit_peak = tri_fit(x_fit, y_fit)
        
        ZSTACK_STATE['fit_peak'] = fit_peak
        update_plot()

    # --- Control Frame ---
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    tk.Button(control_frame, text="Define ROI", command=define_roi).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Fit Focus", command=fit_focus).pack(side=tk.LEFT)
    tk.Button(control_frame, text="Exit", command=root.destroy).pack(side=tk.RIGHT)

    # Initial calculation and plot
    if ZSTACK_STATE.get('roi'):
        calculate_spectrum()
    else:
        update_plot()
        
    root.mainloop()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_plot ---")

    # Setup dummy state
    nz = 21
    z = np.arange(nz)
    # Create a focus curve that peaks at z=10
    spec = 1 / (1 + ((z - 10)**2) / 5)
    
    stack = np.zeros((100, 100, nz))
    # Add a feature that comes into focus
    for i in range(nz):
        val = spec[i]
        stack[40:60, 40:60, i] = val

    ZSTACK_STATE['image_stack'] = stack
    ZSTACK_STATE['z_axis'] = z
    # Pre-define an ROI for the test
    ZSTACK_STATE['roi'] = [40, 40, 60, 60]

    # Launch the GUI
    print("Launching Z-Stack Plot GUI...")
    zstack_plot()

    print("\nTest complete.")
