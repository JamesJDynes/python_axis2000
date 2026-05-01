# stack_process_align_com.py
# Converted from stack_process_align_com.pro
# This file defines a shared state dictionary for the stack alignment tool,
# mimicking the IDL COMMON block 'stack_process_align_common'.

STACK_PROCESS_ALIGN_STATE = {
    # Structure to hold widget IDs and parameters
    'stack_align_par': None,
    
    # Display parameters
    'img_zoom': 1,
    'plot_rows': 200,
    'plot_cols': 300,
    
    # Color indices (placeholders for palette indices)
    'x_shift_color_index': 0,
    'y_shift_color_index': 0,
    'white_color_index': 255,
    'x_shift_plot_index': 0,
    'y_shift_plot_index': 0,
    'white_plot_index': 255,
    'top_color_index': 255,
    
    # Color tables
    'r': [],
    'g': [],
    'b': [],
    
    # Image display settings
    'disp_min': 0.0,
    'disp_max': 255.0,
    'disp_gamma': 1.0,
    
    # Shift data
    'x_shift': [],
    'y_shift': [],
    'shift_file': '',
    'maxshift': 10,
    
    # File list
    'filename_info_list': []
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- STACK_PROCESS_ALIGN_STATE Initial Values ---")
    # Pretty print the dictionary
    import json
    # Use a custom encoder or string conversion for non-serializable types if needed
    # For this simple dict, json.dumps should work fine for basic types
    print(json.dumps(STACK_PROCESS_ALIGN_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    STACK_PROCESS_ALIGN_STATE['img_zoom'] = 2
    STACK_PROCESS_ALIGN_STATE['x_shift'] = [0, 1, 2, 1, 0]
    STACK_PROCESS_ALIGN_STATE['shift_file'] = 'shifts.dat'
    
    print("\n--- STACK_PROCESS_ALIGN_STATE Modified Values ---")
    print(f"img_zoom: {STACK_PROCESS_ALIGN_STATE['img_zoom']}")
    print(f"x_shift: {STACK_PROCESS_ALIGN_STATE['x_shift']}")
    print(f"shift_file: '{STACK_PROCESS_ALIGN_STATE['shift_file']}'")
    
    # Verification
    assert STACK_PROCESS_ALIGN_STATE['img_zoom'] == 2
    assert len(STACK_PROCESS_ALIGN_STATE['x_shift']) == 5
    
    print("\nTest passed.")
