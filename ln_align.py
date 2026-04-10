import numpy as np
import tkinter as tk
from scipy.interpolate import interp1d
from scipy.ndimage import map_coordinates

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def SetGraf(window_name): pass
def PlotBuf(buf_num): print(f"Plotting buffer {buf_num}")
def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def DIndex(x, y, struct):
    x_idx = np.argmin(np.abs(struct['x'] - x))
    y_idx = np.argmin(np.abs(struct['y'] - y))
    return (x_idx, y_idx)

def CURSOR(x_var, y_var, **kwargs):
    """Placeholder for CURSOR, simulates user clicks."""
    if not hasattr(CURSOR, "click_count"): CURSOR.click_count = 0
    if CURSOR.click_count == 0:
        x_var[0], y_var[0] = 10.0, 10.0
        CURSOR.click_count = 1
    else:
        x_var[0], y_var[0] = 90.0, 90.0
        CURSOR.click_count = 0
    return x_var, y_var

def ln_align(curve=False):
    """
    Tilts a linescan by a user-defined line to correct for drift.
    """
    
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf)
    
    if not tmp or tmp.get('t') != '2d':
        print("Linescans align: not for spectra or empty buffer.")
        return

    SetGraf('MainImg')
    
    # --- Get reference line from user ---
    if not curve:
        # Linear alignment
        print("Linescans align: linear. Select first point")
        x1_list, y1_list = [0.0], [0.0]
        CURSOR(x1_list, y1_list, up=True, data=True)
        x1, y1 = x1_list[0], y1_list[0]
        
        print("Select second point")
        x2_list, y2_list = [0.0], [0.0]
        CURSOR(x2_list, y2_list, up=True, data=True)
        x2, y2 = x2_list[0], y2_list[0]
        
        # Create a reference line from the two points
        # We need a y-value for every x-pixel in the image
        ref_line_y = np.interp(tmp['x'], [x1, x2], [y1, y2])
        
    else:
        # Curved line alignment
        # This requires an interactive ROI selection, which we'll simulate.
        print("Linescans align: Curved. Define a curve on the plot.")
        # In a real app, this would use something like matplotlib's PolygonSelector
        # For simulation, let's define a simple curve.
        sim_x = np.linspace(tmp['x'][0], tmp['x'][-1], 10)
        sim_y = (tmp['y'][-1] - tmp['y'][0]) / 2 + 10 * np.sin(sim_x / 10)
        
        # Interpolate this curve to the full x-axis
        ref_line_y = np.interp(tmp['x'], sim_x, sim_y)

    # --- Align the data ---
    # The goal is to shift each column (spectrum) vertically so that the
    # feature defined by `ref_line_y` becomes a horizontal line.
    
    # Let's choose the center of the reference line as the target y-position
    target_y = np.mean(ref_line_y)
    
    # Calculate the shift needed for each column
    # The shift is the difference between the target and the reference line
    shifts = target_y - ref_line_y
    
    # --- Apply shifts using interpolation ---
    # For each column (each x-point), we need to resample it with the calculated shift.
    
    data = tmp['d'] # Assumes (nx, ny)
    nx, ny = data.shape
    aligned_data = np.zeros_like(data)
    
    # Create a grid of y-coordinates for the original data
    y_coords_orig = tmp['y']
    
    for i in range(nx):
        # The new y-coordinates for this column are the original ones plus the shift
        y_coords_shifted = y_coords_orig + shifts[i]
        
        # We want to evaluate the original column at the *unshifted* y-coordinates.
        # This is an inverse mapping. We are asking: "For each pixel in the new
        # aligned image, where did it come from in the old image?"
        # A pixel at (i, j) in the new image corresponds to a physical y-coord of y_coords_orig[j].
        # We need to find what value the *original* column had at that physical coord.
        # The original column's physical coords were `y_coords_shifted`.
        
        # So, we interpolate the original column `data[i, :]` which is defined at
        # `y_coords_shifted`, onto the new regular grid `y_coords_orig`.
        
        # Use numpy's interpolation
        aligned_data[i, :] = np.interp(
            y_coords_orig,          # New x-points (the regular grid)
            y_coords_shifted,       # Old x-points (the shifted grid)
            data[i, :],             # Old y-points
            left=np.nan, right=np.nan # Mark extrapolated points as NaN
        )
        
    # Handle NaNs from extrapolation by filling with nearest value
    # A simple forward and backward fill
    for i in range(nx):
        col = aligned_data[i, :]
        mask = np.isnan(col)
        col[mask] = np.interp(np.flatnonzero(mask), np.flatnonzero(~mask), col[~mask])
        aligned_data[i, :] = col

    # --- Update the data structure ---
    tmp['d'] = aligned_data
    tmp['dl'] = 'Aln ' + tmp.get('dl', '')
    
    # Put result in buffer 0
    HANDLE_VALUE(0, tmp, set_val=True)
    PlotBuf(0)
    
    print("Linescan alignment complete.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ln_align ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['CurBuf'] = 0
    
    # Create a dummy linescan with a tilted feature
    x = np.linspace(0, 100, 101)
    y = np.linspace(0, 50, 51)
    xx, yy = np.meshgrid(x, y, indexing='ij')
    
    # A feature (peak) whose y-position drifts with x
    feature_pos = 25 + 0.1 * xx
    d = np.exp(-((yy - feature_pos)**2) / 5**2)
    
    AXIS_STATE['Data'][0] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Tilted Linescan'}
    
    # Mock user input (linear alignment)
    # We'll provide clicks that define the tilted line
    click_points = iter([([0], [25]), ([100], [35])])
    def mock_cursor(x_var, y_var, **kwargs):
        x_var[0], y_var[0] = next(click_points)
    CURSOR = mock_cursor
    
    # Run the alignment
    ln_align(curve=False)
    
    # --- Verification ---
    aligned_img = AXIS_STATE['Data'][0]['d']
    
    # The peak of the feature should now be at a constant y-index
    peak_indices = np.argmax(aligned_img, axis=1)
    
    print(f"Peak indices of aligned image: {peak_indices[:10]}...")
    print(f"Standard deviation of peak position: {np.std(peak_indices):.2f}")
    
    # The standard deviation should be very small if the line is now horizontal
    assert np.std(peak_indices) < 1.0
    print("Test passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        ax1.imshow(d.T, aspect='equal', origin='lower', extent=[x[0], x[-1], y[0], y[-1]])
        ax1.set_title("Original Tilted Linescan")
        ax2.imshow(aligned_img.T, aspect='equal', origin='lower', extent=[x[0], x[-1], y[0], y[-1]])
        ax2.set_title("Aligned Linescan")
        plt.show()
    except ImportError:
        pass
