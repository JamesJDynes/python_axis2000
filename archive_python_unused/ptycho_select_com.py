# ptycho_select_com.py
# Converted from ptycho_select_com.pro
# This file defines a shared state dictionary for the ptychography selection widget,
# mimicking the IDL COMMON block.

PT_STATE = {
    # The selected item from the ptychography file
    'pt_item': '',
    
    # The index of the selected item in the list
    'pt_item_index': 0,
    
    # The list of available items to select from
    'pt_item_list': []
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- PT_STATE Initial Values ---")
    for key, value in PT_STATE.items():
        print(f"{key}: {value}")
        
    # Demonstrate modifying the state
    PT_STATE['pt_item_list'] = [
        'Diffraction_stack',
        'Illumination_map',
        'STXM_image'
    ]
    PT_STATE['pt_item_index'] = 2
    PT_STATE['pt_item'] = 'STXM_image'
    
    print("\n--- PT_STATE Modified Values ---")
    print(f"pt_item_list: {PT_STATE['pt_item_list']}")
    print(f"pt_item_index: {PT_STATE['pt_item_index']}")
    print(f"pt_item: {PT_STATE['pt_item']}")
