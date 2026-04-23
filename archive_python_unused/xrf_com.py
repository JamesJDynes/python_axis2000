# xrf_com.py
# Converted from xrf_com.pro
# This file defines a shared state dictionary for XRF data processing,
# mimicking the IDL COMMON block 'xrf_com'.

XRF_STATE = {
    # Widget IDs
    'xrf_base': None,
    'xrf_file': None,
    'xrf_path': None,
    'xrf_read': None,
    'xrf_exit': None,
    'xrf_plot': None,
    'xrf_list': None,
    'xrf_extract': None,
    
    # Data and parameters
    'xrf_nrg': None,
    'xrf_spec': None,
    'xrf_elist': None,
    'xrf_nlist': 0,
    'xrf_e_start': 0.0,
    'xrf_e_stop': 0.0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- XRF_STATE Initial Values ---")
    import json
    print(json.dumps(XRF_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    XRF_STATE['xrf_nlist'] = 5
    XRF_STATE['xrf_e_start'] = 7000.0
    
    print("\n--- XRF_STATE Modified Values ---")
    print(f"xrf_nlist: {XRF_STATE['xrf_nlist']}")
    print(f"xrf_e_start: {XRF_STATE['xrf_e_start']}")
    
    # Verification
    assert XRF_STATE['xrf_nlist'] == 5
    assert XRF_STATE['xrf_e_start'] == 7000.0
    
    print("\nTest passed.")
