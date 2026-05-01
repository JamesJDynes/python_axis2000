# zstack_save_common.py
# Converted from zstack_save_common.pro
# This file defines a shared state dictionary for the Z-stack save tool,
# mimicking the IDL COMMON block 'zstack_save_common'.

ZSTACK_SAVE_STATE = {
    # Widget IDs
    'zstack_save_par': None,
    
    # File and path information
    'filename_list': [],
    'filesave': '',
    'filename_header': '',
    
    # Flags and control variables
    'sa_debug': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_SAVE_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_SAVE_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_SAVE_STATE['filesave'] = 'my_zstack'
    ZSTACK_SAVE_STATE['sa_debug'] = 1
    
    print("\n--- ZSTACK_SAVE_STATE Modified Values ---")
    print(f"filesave: '{ZSTACK_SAVE_STATE['filesave']}'")
    print(f"sa_debug: {ZSTACK_SAVE_STATE['sa_debug']}")
    
    # Verification
    assert ZSTACK_SAVE_STATE['filesave'] == 'my_zstack'
    assert ZSTACK_SAVE_STATE['sa_debug'] == 1
    
    print("\nTest passed.")
