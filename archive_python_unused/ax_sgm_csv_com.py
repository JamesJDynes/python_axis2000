# ax_sgm_csv_com.py
# Converted from ax_sgm_csv_com.pro
# This file defines a shared state dictionary for processing SGM CSV files,
# mimicking the IDL COMMON block 'AX_SGM_CSV'.

AX_SGM_CSV_STATE = {
    # Header of the columns in the CSV file
    'col_header': [],
    
    # Energy data array
    'sgm_energy': None,
    
    # Signal data array
    'sgm_signal': None,
    
    # I0 (normalization) data array
    'sgm_io': None,
    
    # List of available acquisition modes (e.g., 'TEY', 'TFY')
    'sgm_mode_list': [],
    
    # The currently selected acquisition mode
    'sgm_mode': ''
}

# To use this shared state in other modules, import the dictionary:
# from ax_sgm_csv_com import AX_SGM_CSV_STATE
#
# Example of accessing a value:
# energy_data = AX_SGM_CSV_STATE['sgm_energy']
#
# Example of setting a value:
# AX_SGM_CSV_STATE['sgm_mode'] = 'TEY'

if __name__ == "__main__":
    print("--- AX_SGM_CSV_STATE Initial Values ---")
    for key, value in AX_SGM_CSV_STATE.items():
        if value is None or isinstance(value, (list, bool, int, float, str)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    AX_SGM_CSV_STATE['col_header'] = ['Energy', 'TEY', 'I0']
    AX_SGM_CSV_STATE['sgm_mode'] = 'TEY'
    
    print("\n--- AX_SGM_CSV_STATE Modified Values ---")
    print(f"col_header: {AX_SGM_CSV_STATE['col_header']}")
    print(f"sgm_mode: {AX_SGM_CSV_STATE['sgm_mode']}")
