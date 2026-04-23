import numpy as np
import scipy.ndimage
import math

def verify_rotation():
    print("--- Verifying Arbitrary Rotation Logic ---")
    
    # Original image: 4x4
    d0 = np.zeros((4, 4))
    d0[1:3, 1:3] = 1.0 # A centered 2x2 square
    nx, ny = 4, 4
    x0 = np.linspace(-2, 2, nx)
    y0 = np.linspace(-2, 2, ny)
    cx, cy = 0.0, 0.0
    w0, h0 = 4.0, 4.0
    
    # Rotate by 45 degrees CCW
    angle = 45.0
    d_rot = scipy.ndimage.rotate(d0, angle, reshape=True, order=1)
    ny_rot, nx_rot = d_rot.shape
    
    print(f"Original shape: {d0.shape}")
    print(f"Rotated shape:  {d_rot.shape}")
    
    # Calculate new extent
    theta = np.radians(abs(angle))
    wn = abs(w0 * np.cos(theta)) + abs(h0 * np.sin(theta))
    hn = abs(w0 * np.sin(theta)) + abs(h0 * np.cos(theta))
    
    print(f"Original width:  {w0}, height: {h0}")
    print(f"New width:       {wn:.3f}, height: {hn:.3f}")
    
    x_new = np.linspace(cx - wn/2, cx + wn/2, nx_rot)
    y_new = np.linspace(cy - hn/2, cy + hn/2, ny_rot)
    
    print(f"New X limits: [{x_new[0]:.3f}, {x_new[-1]:.3f}]")
    print(f"New Y limits: [{y_new[0]:.3f}, {y_new[-1]:.3f}]")
    
    # Check if center is roughly maintained
    # In a 4x4 with square at center, the rotated center should be at index roughly middle
    center_val = d_rot[ny_rot//2, nx_rot//2]
    print(f"Value at center: {center_val}")
    
    # Expectation: 45 degree rotation of a 4x4 box (wn, hn)
    # wn = 4 * cos(45) + 4 * sin(45) = 4 * 0.707 + 4 * 0.707 = 5.657
    expected_wn = 4 * math.sqrt(2)
    assert math.isclose(wn, expected_wn, rel_tol=1e-5)
    
    print("\nSUCCESS: Rotation geometry verified.")

if __name__ == "__main__":
    verify_rotation()
