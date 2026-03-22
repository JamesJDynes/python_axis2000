import numpy as np
from tkinter import filedialog

def gen_e(file=None):
    """
    Generates a list of energies from start and step parameters.
    
    This function reads a file where each row contains [start_energy, step_size]
    and generates a continuous energy axis.
    
    Args:
        file (str, optional): The name of the file with the {start, step} list.
                              If not provided, a dialog is opened.
                              
    Returns:
        np.ndarray: A 1D array of energy values, or None on failure.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title='Select Energy limits, step file',
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
    if not file:
        return None
        
    try:
        # Read the file, assuming two columns: start_energy, step_size
        e_limits_step = np.loadtxt(file)
        
        if e_limits_step.ndim != 2 or e_limits_step.shape[1] != 2:
            print("Error: File must contain two columns [start_energy, step_size].")
            return None
            
    except Exception as e:
        print(f"Error reading file: {e}")
        return None
        
    # Sort by the start energy to ensure correct order
    e_limits_step = e_limits_step[e_limits_step[:, 0].argsort()]
    
    # The last row in the file defines the final energy point
    # We need to add a final "limit" to the list to know where to stop.
    # The IDL code logic is `while energy(np) LT E_limits_step(0,i+1)`.
    # This implies the last region is defined by the start of the *next* region.
    # We need a final endpoint. Let's assume the last step is taken once.
    
    # A more robust interpretation is to build the energy axis region by region.
    
    energy_parts = []
    
    # The first point is the start of the first region
    start_e = e_limits_step[0, 0]
    
    for i in range(len(e_limits_step) - 1):
        # Current region's parameters
        region_start = e_limits_step[i, 0]
        step = e_limits_step[i, 1]
        
        # Next region's start is the end of the current region
        region_end = e_limits_step[i + 1, 0]
        
        # Generate points for the current region
        # Use np.arange which is good for step-based sequences
        # The endpoint is exclusive, so we need to handle that carefully.
        num_steps = int(round((region_end - region_start) / step))
        
        # Generate points, excluding the endpoint which is the start of the next region
        region_points = region_start + np.arange(num_steps) * step
        energy_parts.append(region_points)
        
    # Handle the very last region/point
    # The IDL code doesn't explicitly handle the last region, it just stops.
    # Let's add the final start point.
    energy_parts.append(np.array([e_limits_step[-1, 0]]))
    
    # Concatenate all parts
    energy = np.concatenate(energy_parts)
    
    return energy

if __name__ == "__main__":
    # --- Test Harness ---
    import os
    
    print("--- Testing gen_e ---")
    
    # Create a dummy input file
    dummy_file = "energy_steps.txt"
    with open(dummy_file, "w") as f:
        f.write("280.0  0.5\n")  # From 280 to 285, step 0.5
        f.write("285.0  0.1\n")  # From 285 to 290, step 0.1
        f.write("290.0  1.0\n")  # From 290 to 300, step 1.0
        f.write("300.0  0.0\n")  # Final point
        
    # Mock file dialog
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Run the function
    energy_axis = gen_e()
    
    if energy_axis is not None:
        print(f"Generated {len(energy_axis)} energy points.")
        print(f"First 5 points: {energy_axis[:5]}")
        print(f"Last 5 points: {energy_axis[-5:]}")
        
        # Verification
        # Region 1: 280 to 284.5 (10 points)
        # Region 2: 285 to 289.9 (50 points)
        # Region 3: 290 to 299.0 (10 points)
        # Final point: 300
        # Total = 10 + 50 + 10 + 1 = 71 points
        
        assert len(energy_axis) == 71
        assert np.isclose(energy_axis[10], 285.0)
        assert np.isclose(energy_axis[-1], 300.0)
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
