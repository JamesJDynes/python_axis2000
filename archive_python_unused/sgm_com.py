# sgm_com.py
# Converted from sgm_com.pro
# This file defines a shared state dictionary for SGM data readers,
# mimicking the IDL COMMON block 'sgm_com'.

SGM_STATE = {
    # File and path information
    'sgm_file': '',
    'sgm_path': '',
    
    # Parsed header information from the SGM file
    'sgm_header': None,
    
    # Data arrays
    'diode': None,
    'tey': None,
    'mca': None,
    'pfy': None,
    
    # Axis information
    'x': None,
    'y': None,
    'z': None,
    
    # Scan parameters
    'n_rows': 0,
    'n_cols': 0,
    'n_z': 0,
    'x_start': 0.0,
    'x_stop': 0.0,
    'y_start': 0.0,
    'y_stop': 0.0,
    'z_start': 0.0,
    'z_stop': 0.0,
    
    # Miscellaneous state
    'old_file': ''
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- SGM_STATE Initial Values ---")
    # Pretty print the dictionary
    import json
    print(json.dumps(SGM_STATE, indent=2))
        
    # Demonstrate modifying the state
    SGM_STATE['sgm_file'] = 'scan_001.h5'
    SGM_STATE['n_rows'] = 100
    SGM_STATE['n_cols'] = 120
    
    print("\n--- SGM_STATE Modified Values ---")
    print(f"sgm_file: '{SGM_STATE['sgm_file']}'")
    print(f"n_rows: {SGM_STATE['n_rows']}")
    print(f"n_cols: {SGM_STATE['n_cols']}")
    
    # Verification
    assert SGM_STATE['sgm_file'] == 'scan_001.h5'
    assert SGM_STATE['n_rows'] == 100
    
    print("\nTest passed.")
