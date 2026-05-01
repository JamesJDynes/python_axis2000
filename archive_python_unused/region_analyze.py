import numpy as np
import matplotlib.pyplot as plt
from tkinter import simpledialog, messagebox, Tk

# scikit-image is used for polygon masking.
# It needs to be installed: pip install scikit-image
try:
    from skimage.draw import polygon
except ImportError:
    print("This script requires scikit-image: 'pip install scikit-image'")
    polygon = None

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def splot(s, **kwargs):
    """Placeholder for plotting a 1D spectrum."""
    print(f"Plotting 1D spectrum: {s.get('dl', 'No Label')}")
    # In a real app, this would open a plot window.
    # plt.figure()
    # plt.plot(s['x'], s['d'])
    # plt.title(s['dl'])
    # plt.xlabel(s['xl'])
    # plt.ylabel(s['yl'])
    # plt.show()

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"Data updated in buffer {handle}.")
        else:
            print(f"Error: Buffer {handle} is out of range.")

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def region_analyze():
    """
    Analyzes regions of interest (ROIs) in a 3D data stack.
    Allows user to draw polygon ROIs on an average image and calculates
    the spectrum within each ROI.
    """
    if polygon is None:
        messagebox.showerror("Dependency Error", "Scikit-image is required for this function.")
        return

    cur_buf = AXIS_STATE.get('CurBuf', 0)
    s = AXIS_STATE.get('Data', [])[cur_buf]

    if not isinstance(s, dict) or s.get('t') != '3d':
        messagebox.showerror("Error", "The current buffer does not contain a valid 3D data stack.")
        return

    # --- Main Interaction Loop ---
    root = Tk()
    root.withdraw()

    # Create an average image for display
    avg_image = np.mean(s['d'], axis=2)
    nx, ny = avg_image.shape

    while True:
        # Display the average image for ROI selection
        fig, ax = plt.subplots()
        ax.imshow(avg_image.T, origin='lower', cmap='gray', aspect='equal')
        ax.set_title(f"Analyze Regions for: {s.get('dl', '')}")
        ax.set_xlabel(s.get('xl', 'X'))
        ax.set_ylabel(s.get('yl', 'Y'))
        
        # Main menu using a simple dialog
        choice = simpledialog.askstring(
            "Region Analysis",
            "Enter 'roi' to define a new ROI,\n"
            "'total' to calculate the total spectrum,\n"
            "or click Cancel (or type 'done') to finish.",
            parent=root
        )

        if choice is None or choice.lower() in ['done', 'cancel', '']:
            plt.close(fig)
            break

        if choice.lower() == 'roi':
            # --- Define ROI and Calculate Spectrum ---
            ax.set_title("Click points to define polygon. Right-click to finish.")
            plt.draw()
            
            points = plt.ginput(n=-1, timeout=-1)
            
            if len(points) < 3:
                messagebox.showwarning("Warning", "An ROI requires at least 3 points.")
                continue

            dest_buf = get_num(prompt="Destination buffer for this ROI spectrum?", val=cur_buf + 1)
            if dest_buf is None: continue

            # Get polygon vertices
            r = np.array([p[1] for p in points])
            c = np.array([p[0] for p in points])
            
            # Create a mask from the polygon
            rr, cc = polygon(r, c, (ny, nx))
            mask = np.zeros((nx, ny), dtype=bool)
            mask[cc, rr] = True
            
            # Calculate the mean spectrum within the mask
            roi_spectrum = np.array([s['d'][:, :, i][mask].mean() for i in range(s['d'].shape[2])])
            
            # Create and store the new 1D structure
            s_roi = {
                't': '1d', 'x': s['z'], 'd': roi_spectrum, 'dn': roi_spectrum.copy(),
                'xl': s.get('zl', 'Energy'), 'yl': 'Avg. Intensity',
                'dl': f"ROI spectrum from '{s.get('dl', '')}'"
            }
            HANDLE_VALUE(dest_buf, s_roi, set_val=True)
            splot(s_roi) # Display the new spectrum

        elif choice.lower() == 'total':
            # --- Calculate Total Spectrum ---
            dest_buf = get_num(prompt="Destination buffer for TOTAL spectrum?", val=cur_buf + 1)
            if dest_buf is None: continue
            
            total_spectrum = s['d'].mean(axis=(0, 1))
            
            s_total = {
                't': '1d', 'x': s['z'], 'd': total_spectrum, 'dn': total_spectrum.copy(),
                'xl': s.get('zl', 'Energy'), 'yl': 'Avg. Intensity',
                'dl': f"Total spectrum of '{s.get('dl', '')}'"
            }
            HANDLE_VALUE(dest_buf, s_total, set_val=True)
            splot(s_total)

        plt.close(fig)

    print("Region analysis finished.")


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing region_analyze ---")

    # Create a dummy 3D stack (10x10 images, 5 energy points)
    # with a "hotspot" in the top-left corner.
    stack = np.zeros((10, 10, 5))
    stack[0:5, 0:5, :] = 100.0 # Hotspot
    
    dummy_s = {
        't': '3d', 'x': np.arange(10), 'y': np.arange(10), 'z': np.arange(5) * 10 + 280,
        'd': stack, 'dl': 'Test Stack', 'zl': 'Energy (eV)'
    }
    
    # Setup mock state
    AXIS_STATE['CurBuf'] = 0
    AXIS_STATE['Data'] = [dummy_s, None, None] # Buffers 0, 1, 2

    # Mock the GUI interactions
    # 1. User types 'roi'
    # 2. User selects buffer 1 for the destination
    # 3. User clicks a polygon around the hotspot
    # 4. User types 'done'
    
    user_choices = iter(['roi', 'done'])
    simpledialog.askstring = lambda *args, **kwargs: next(user_choices)
    simpledialog.askinteger = lambda *args, **kwargs: 1 # Put result in buffer 1
    
    # Mock the polygon drawing to select the hotspot (0,0) to (5,5)
    original_ginput = plt.ginput
    plt.ginput = lambda *args, **kwargs: [(0, 0), (5, 0), (5, 5), (0, 5)]

    # Run the function
    region_analyze()
    
    # Restore mock
    plt.ginput = original_ginput

    # Verification
    print("\nVerifying results...")
    result_spec = AXIS_STATE['Data'][1]
    if result_spec:
        assert result_spec['t'] == '1d'
        # The average of the ROI should be 100.0 for all energy points
        assert np.allclose(result_spec['d'], 100.0)
        print("ROI spectrum correctly calculated.")
        print("Test passed.")
    else:
        print("Test failed: No spectrum was generated.")

    print("\nTest complete.")
