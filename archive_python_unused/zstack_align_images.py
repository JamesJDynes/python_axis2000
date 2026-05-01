import numpy as np

# SciPy and Scikit-image are used for alignment.
# They need to be installed: pip install scipy scikit-image
try:
    from skimage.registration import phase_cross_correlation
except ImportError:
    print("This script requires Scikit-image: 'pip install scikit-image'")
    phase_cross_correlation = None

def zstack_align_images(image_stack, ref_num):
    """
    Calculates the X and Y shifts required to align each image in a stack
    to a reference image.

    This is a Python conversion of the IDL procedure ZSTACK_ALIGN_IMAGES.

    Args:
        image_stack (np.ndarray): The 3D data stack (nx, ny, nz).
        ref_num (int): The index of the reference image.

    Returns:
        tuple: A tuple containing (x_shift, y_shift) as NumPy arrays.
    """
    if phase_cross_correlation is None:
        print("Error: Scikit-image is not installed.")
        return None, None

    if not isinstance(image_stack, np.ndarray) or image_stack.ndim != 3:
        print("Error: Input must be a 3D NumPy array.")
        return None, None

    nx, ny, nz = image_stack.shape
    
    if not (0 <= ref_num < nz):
        print(f"Error: Reference image number {ref_num} is out of bounds.")
        return None, None

    # Get the reference image
    ref_image = image_stack[:, :, ref_num]
    
    # Initialize shift arrays
    x_shift = np.zeros(nz)
    y_shift = np.zeros(nz)

    print("Calculating shifts for each image...")
    for i in range(nz):
        current_image = image_stack[:, :, i]
        
        # phase_cross_correlation returns (dy, dx) shift needed to align image2 to image1
        # The shift is (reference_image, current_image)
        # The result tells us how to move current_image to match ref_image.
        shift_vector, _, _ = phase_cross_correlation(ref_image, current_image, upsample_factor=10)
        
        # The returned shift is (y, x) for a (row, col) image.
        # In our (nx, ny) convention, this corresponds to (shift_y, shift_x).
        # However, the IDL code seems to assign them differently. Let's be careful.
        # IDL `SHIFT(img, sx, sy)` shifts by sx in x and sy in y.
        # The IDL `dft_reg` returns [err, x, y].
        # Python `phase_cross_correlation` returns [y, x] for a (row, col) array.
        # Our array is (nx, ny) which is (cols, rows) if we map x->cols, y->rows.
        # So the shift vector is (shift_col, shift_row) or (shift_x, shift_y).
        # Let's assume the first element is the shift along axis 0 (x) and second is axis 1 (y).
        
        x_shift[i] = shift_vector[0]
        y_shift[i] = shift_vector[1]

    return x_shift, y_shift

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_align_images ---")

    # Create a dummy 3D stack with a known object and known shifts
    shape = (50, 50, 3)
    base_stack = np.zeros(shape)
    
    # Create a small "object"
    obj = np.ones((5, 5))
    
    # Place the object in each frame with a known shift
    # Frame 0 (reference): Centered
    base_stack[22:27, 22:27, 0] = obj
    # Frame 1: Shifted by (+2 in x, -3 in y)
    base_stack[24:29, 19:24, 1] = obj
    # Frame 2: Shifted by (-1 in x, +1 in y)
    base_stack[21:26, 23:28, 2] = obj

    # Run the alignment calculation
    ref_frame = 0
    calc_x_shifts, calc_y_shifts = zstack_align_images(base_stack, ref_frame)

    if calc_x_shifts is not None:
        # The calculated shifts should be the negative of the applied shifts
        # to move the object back to the reference position.
        expected_x_shifts = np.array([0.0, -2.0, 1.0])
        expected_y_shifts = np.array([0.0, 3.0, -1.0])
        
        print(f"\nExpected X shifts: {expected_x_shifts}")
        print(f"Calculated X shifts: {np.round(calc_x_shifts, 2)}")
        print(f"\nExpected Y shifts: {expected_y_shifts}")
        print(f"Calculated Y shifts: {np.round(calc_y_shifts, 2)}")
        
        assert np.allclose(calc_x_shifts, expected_x_shifts, atol=0.1)
        assert np.allclose(calc_y_shifts, expected_y_shifts, atol=0.1)
        
        print("\nTest passed: Calculated shifts match expected values.")
    else:
        print("Test failed.")

    print("\nTest complete.")
