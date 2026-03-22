import numpy as np

# SciPy is used for shifting.
# It needs to be installed: pip install scipy
try:
    from scipy.ndimage import shift, center_of_mass
except ImportError:
    print("This script requires SciPy: 'pip install scipy'")
    shift = None
    center_of_mass = None

def zstack_shift(image_stack, x_shift, y_shift):
    """
    Applies a series of X and Y shifts to a 3D image stack.

    This is a Python conversion of the IDL procedure ZSTACK_SHIFT.

    Args:
        image_stack (np.ndarray): The 3D data stack (nx, ny, nz).
        x_shift (np.ndarray): A 1D array of shifts for the X-axis.
        y_shift (np.ndarray): A 1D array of shifts for the Y-axis.

    Returns:
        np.ndarray: The new, shifted 3D data stack.
    """
    if shift is None:
        print("Error: SciPy is not installed.")
        return None

    if not isinstance(image_stack, np.ndarray) or image_stack.ndim != 3:
        print("Error: Input must be a 3D NumPy array.")
        return None

    nx, ny, nz = image_stack.shape
    
    if len(x_shift) != nz or len(y_shift) != nz:
        print("Error: Shift arrays must have the same length as the Z-axis of the stack.")
        return None

    # Create an empty array for the shifted stack
    shifted_stack = np.zeros_like(image_stack)

    print("Applying shifts to each image...")
    for i in range(nz):
        # The shift vector for scipy.ndimage.shift is (shift_row, shift_col).
        # In our (nx, ny) convention, this corresponds to (shift_x, shift_y).
        # Note: The sign convention should be consistent with the alignment calculation.
        # A positive shift moves the image content in the positive direction of the axis.
        shift_vector = (x_shift[i], y_shift[i])
        
        # Apply the shift to the i-th slice
        shifted_stack[:, :, i] = shift(image_stack[:, :, i], shift=shift_vector, order=1)

    return shifted_stack

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_shift ---")

    # Create a dummy 3D stack with an object at the center
    shape = (50, 50, 3)
    base_stack = np.zeros(shape)
    obj = np.ones((5, 5))
    base_stack[22:27, 22:27, :] = obj # Object centered in all frames

    # Define shifts to apply
    # Move frame 0 by (0,0), frame 1 by (+2, -3), frame 2 by (-1, +1)
    x_shifts = np.array([0.0, 2.0, -1.0])
    y_shifts = np.array([0.0, -3.0, 1.0])

    # Run the shift function
    result_stack = zstack_shift(base_stack, x_shifts, y_shifts)

    if result_stack is not None and center_of_mass is not None:
        print("\nSuccessfully shifted stack.")
        
        # Verification
        # Calculate the center of mass for each shifted frame
        coms = [center_of_mass(result_stack[:, :, i]) for i in range(3)]
        
        # Original center of mass was approx (24, 24)
        # Expected new centers:
        # Frame 0: (24, 24) + (0, 0) = (24, 24)
        # Frame 1: (24, 24) + (2, -3) = (26, 21)
        # Frame 2: (24, 24) + (-1, 1) = (23, 25)
        
        expected_coms = [
            (24.0, 24.0),
            (26.0, 21.0),
            (23.0, 25.0)
        ]
        
        for i in range(3):
            print(f"  Frame {i} COM: {np.round(coms[i], 1)} (Expected: {expected_coms[i]})")
            assert np.allclose(coms[i], expected_coms[i], atol=0.1)
            
        print("\nTest passed: Object centers are at the correct shifted positions.")
    else:
        print("Test failed.")

    print("\nTest complete.")
