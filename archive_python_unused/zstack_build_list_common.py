# zstack_build_list_common.py
# Converted from zstack_build_list_common.pro
# This file defines a shared state dictionary for the Z-stack build list tool,
# mimicking the IDL COMMON block 'zstack_build_list_common'.

ZSTACK_BUILD_LIST_STATE = {
    # Widget IDs
    'zstack_build_list_par': None,
    
    # File and path information
    'tif_path': '',
    'filename_list': [],
    'n_tif_files': 0,
    
    # Focus parameters
    'focus_start': 0.0,
    'focus_step': 0.0,
    'focus_stop': 0.0,
    'focus_current': 0.0,
    
    # Flags and control variables
    'focus_flag': 0,
    'sa_debug': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_BUILD_LIST_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_BUILD_LIST_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_BUILD_LIST_STATE['focus_step'] = 0.1
    ZSTACK_BUILD_LIST_STATE['tif_path'] = '/data/zstack/'
    
    print("\n--- ZSTACK_BUILD_LIST_STATE Modified Values ---")
    print(f"focus_step: {ZSTACK_BUILD_LIST_STATE['focus_step']}")
    print(f"tif_path: '{ZSTACK_BUILD_LIST_STATE['tif_path']}'")
    
    # Verification
    assert ZSTACK_BUILD_LIST_STATE['focus_step'] == 0.1
    assert ZSTACK_BUILD_LIST_STATE['tif_path'] == '/data/zstack/'
    
    print("\nTest passed.")
