import numpy as np

def verify_cropping():
    print("--- Verifying Export Cropping Logic ---")
    
    # 1. Create Mock Stack (nx=10, ny=10, nz=5)
    nx, ny, nz = 10, 10, 5
    d = np.zeros((nx, ny, nz))
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                d[i, j, k] = i * 100 + j * 10 + k
    
    # Use integers for axes to avoid precision issues in test
    x_axis = np.arange(nx).astype(float) # 0, 1, 2...
    y_axis = np.arange(ny).astype(float)
    z_axis = np.arange(nz).astype(float) + 280.0
    
    # 2. Define Export Ranges
    e_range = [281.0, 283.0] # 281, 282, 283 (3 points)
    x_range = [2.0, 5.0]     # 2, 3, 4, 5 (4 points)
    y_range = [4.0, 7.0]     # 4, 5, 6, 7 (4 points)
    
    # 3. Logic
    z_mask = (z_axis >= e_range[0]) & (z_axis <= e_range[1])
    x_mask = (x_axis >= x_range[0]) & (x_axis <= x_range[1])
    y_mask = (y_axis >= y_range[0]) & (y_axis <= y_range[1])
    
    cropped_d = d[x_mask, :, :][:, y_mask, :][:, :, z_mask]
    
    print(f"Indices X: {np.where(x_mask)[0]}")
    print(f"Indices Y: {np.where(y_mask)[0]}")
    print(f"Indices Z: {np.where(z_mask)[0]}")
    print(f"Cropped shape: {cropped_d.shape}")
    
    # 4. Assert
    assert cropped_d.shape == (4, 4, 3), f"Expected (4,4,3), got {cropped_d.shape}"
    
    # Val check
    # [0, 0, 0] in cropped is original [2, 4, 281-280=1] -> val 241
    # [3, 3, 2] in cropped is original [5, 7, 283-280=3] -> val 573
    assert cropped_d[0, 0, 0] == 241
    assert cropped_d[-1, -1, -1] == 573
    
    print("\nSUCCESS: Export cropping logic verified.")

if __name__ == "__main__":
    verify_cropping()
