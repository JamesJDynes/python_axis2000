import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def get_text(prompt, val, **kwargs):
    return simpledialog.askstring("Input", prompt, initialvalue=val)

def make_tomo_list(file=None, folder_name=None, angle=None):
    """
    Generates a list of folder names and their corresponding tilt angles
    for a tomography series.
    """
    
    # --- Get the root directory ---
    directory = filedialog.askdirectory(title="Select the root directory of the tomography stacks")
    if not directory:
        print("No directory selected.")
        return
        
    print(f"Selected directory: {directory}")
    
    # --- Get the list of folders ---
    if folder_name is None:
        # Find all subdirectories in the selected directory
        try:
            folder_names = sorted([
                d for d in os.listdir(directory) 
                if os.path.isdir(os.path.join(directory, d))
            ])
            num = len(folder_names)
        except Exception as e:
            print(f"Error reading directories: {e}")
            return
    else:
        folder_names = folder_name
        num = len(folder_names)
        
    if num == 0:
        print("No subdirectories found.")
        return
        
    # --- Get the list of angles ---
    if angle is None:
        # Prompt user for start angle and step
        try:
            start_angle_str = get_text(prompt='Start angle', val='-60')
            step_str = get_text(prompt='Step angle', val='2')
            
            start_angle = float(start_angle_str)
            step = float(step_str)
            
            angles = start_angle + (step * np.arange(num))
        except (ValueError, TypeError):
            print("Invalid angle input.")
            return
    else:
        angles = angle
        
    if len(angles) != num:
        print("Error: Number of angles does not match number of folders.")
        return
        
    # --- Print the list for verification ---
    print("\n--- Tomography List ---")
    for i in range(num):
        print(f"{folder_names[i]}, {angles[i]}")
        
    # --- Get output filename and write the file ---
    if not file:
        file = filedialog.asksaveasfilename(
            title="Save Tomography List As...",
            defaultextension=".lst",
            filetypes=[("List files", "*.lst"), ("All files", "*.*")]
        )
    
    if not file:
        print("Save cancelled.")
        return
        
    try:
        with open(file, 'w') as f:
            # Write the root directory path on the first line
            f.write(directory + '\n')
            
            # Write the folder,angle pairs
            for i in range(num):
                f.write(f"{folder_names[i]}, {angles[i]}\n")
                
        axis_log(f'Folder list for tomo written to {os.path.basename(file)}')
        
    except Exception as e:
        print(f"Error writing to file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    import numpy as np
    
    print("--- Testing make_tomo_list ---")
    
    # Create a dummy directory structure
    root_dir = "test_tomo_root"
    os.makedirs(os.path.join(root_dir, "stack_01"), exist_ok=True)
    os.makedirs(os.path.join(root_dir, "stack_02"), exist_ok=True)
    os.makedirs(os.path.join(root_dir, "stack_03"), exist_ok=True)
    
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askdirectory = lambda **kwargs: root_dir
    filedialog.asksaveasfilename = lambda **kwargs: "test_tomo.lst"
    
    # Mock text input for angles
    angle_inputs = iter(['-30', '30']) # start, step
    simpledialog.askstring = lambda *args, **kwargs: next(angle_inputs)
    
    # Run the function
    make_tomo_list()
    
    # Verify the output file
    output_file = "test_tomo.lst"
    if os.path.exists(output_file):
        print(f"\nVerified that '{output_file}' was created.")
        with open(output_file, 'r') as f:
            content = f.read()
            print("\nFile content:")
            print(content)
            
        lines = content.strip().split('\n')
        assert lines[0] == root_dir
        assert "stack_01, -30.0" in lines[1]
        assert "stack_02, 0.0" in lines[2]
        assert "stack_03, 30.0" in lines[3]
        print("Test passed.")
    else:
        print("Test failed: Output file not created.")
        
    # Cleanup
    import shutil
    if os.path.exists(root_dir): shutil.rmtree(root_dir)
    if os.path.exists(output_file): os.remove(output_file)
    
    print("\nTest complete.")
