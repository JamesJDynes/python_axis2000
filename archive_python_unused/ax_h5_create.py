import h5py
import numpy as np

def _create_recursive(h5_group, data_dict):
    """
    Recursively creates groups and datasets in an HDF5 file from a nested dictionary.
    """
    for key, value in data_dict.items():
        if isinstance(value, dict):
            # If the value is another dictionary, create a group
            new_group = h5_group.create_group(key)
            _create_recursive(new_group, value)
        elif isinstance(value, (np.ndarray, list, tuple, int, float, str, bytes)):
            # If the value is a dataset-compatible type, create a dataset
            h5_group.create_dataset(key, data=value)
        else:
            print(f"Warning: Cannot save type {type(value)} for key '{key}'. Skipping.")

def ax_h5_create(filename, data_structure):
    """
    Creates an HDF5 file from a nested dictionary structure.
    
    This is a Python conversion of the IDL function AX_H5_CREATE, which
    was a wrapper around H5_CREATE.
    
    Args:
        filename (str): The name of the HDF5 file to create.
        data_structure (dict): A nested dictionary representing the desired HDF5 structure.
                               Keys become group/dataset names, and values become datasets
                               or are recursively processed if they are dicts.
    """
    if not isinstance(data_structure, dict):
        print("Error: data_structure must be a dictionary.")
        return

    try:
        with h5py.File(filename, 'w') as f:
            _create_recursive(f, data_structure)
        print(f"Successfully created HDF5 file: {filename}")
    except Exception as e:
        print(f"An error occurred while creating the HDF5 file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_h5_create ---")
    
    # 1. Define a nested dictionary structure to mimic an HDF5 layout
    test_structure = {
        'entry1': {
            'measurement': {
                'image_data': np.arange(100).reshape(10, 10),
                'energy': np.linspace(280, 300, 10),
                'metadata': {
                    'dwell_time': 1.5,
                    'sample_name': 'Test Sample'
                }
            }
        },
        'version': 2.0
    }
    
    test_filename = "test_output.h5"
    
    # 2. Call the function to create the file
    ax_h5_create(test_filename, test_structure)
    
    # 3. Verify the file was created and has the correct structure
    try:
        with h5py.File(test_filename, 'r') as f:
            print(f"\nVerifying content of '{test_filename}':")
            
            # Check for a dataset
            if 'version' in f:
                print(f"Version: {f['version'][()]}")
                assert f['version'][()] == 2.0
            
            # Check for a nested group and dataset
            if 'entry1/measurement/energy' in f:
                energy_data = f['entry1/measurement/energy'][:]
                print(f"Energy data shape: {energy_data.shape}")
                assert len(energy_data) == 10
            
            print("\nVerification successful.")
            
    except Exception as e:
        print(f"\nVerification failed: {e}")
    finally:
        # 4. Clean up the test file
        import os
        if os.path.exists(test_filename):
            os.remove(test_filename)
            print(f"Cleaned up '{test_filename}'.")
