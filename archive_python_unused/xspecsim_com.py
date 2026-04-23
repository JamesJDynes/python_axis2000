# xspecsim_com.py
# Converted from xspecsim_com.pro
# This file defines a shared state dictionary for the X-ray spectrum simulator,
# mimicking the IDL COMMON block 'xas_sim_com'.

XAS_SIM_STATE = {
    # Widget IDs
    'sim_base': None,
    'sim_plot': None,
    'sim_accept': None,
    'sim_exit': None,
    
    # Component file paths
    'sim_file1': None,
    'sim_file2': None,
    'sim_file3': None,
    'sim_file4': None,
    'sim_file5': None,
    
    # Component data (structures/dictionaries)
    'sim_s1': None,
    'sim_s2': None,
    'sim_s3': None,
    'sim_s4': None,
    'sim_s5': None,
    
    # Component weights (from sliders)
    'sim_w1': 0.0,
    'sim_w2': 0.0,
    'sim_w3': 0.0,
    'sim_w4': 0.0,
    'sim_w5': 0.0,
    
    # Resulting simulated spectrum
    'sim_s': None
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- XAS_SIM_STATE Initial Values ---")
    import json
    print(json.dumps(XAS_SIM_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    XAS_SIM_STATE['sim_w1'] = 0.5
    XAS_SIM_STATE['sim_file1'] = 'component1.txt'
    
    print("\n--- XAS_SIM_STATE Modified Values ---")
    print(f"sim_w1: {XAS_SIM_STATE['sim_w1']}")
    print(f"sim_file1: '{XAS_SIM_STATE['sim_file1']}'")
    
    # Verification
    assert XAS_SIM_STATE['sim_w1'] == 0.5
    assert XAS_SIM_STATE['sim_file1'] == 'component1.txt'
    
    print("\nTest passed.")
