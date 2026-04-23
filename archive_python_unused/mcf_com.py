# mcf_com.py
# Converted from mcf_com.pro
# This file defines a shared state dictionary for multi-column file (MCF) operations,
# mimicking the IDL COMMON block 'MCF_EVENT'.

MCF_STATE = {
    # Original variable: mcf (likely a structure or array, context dependent)
    'mcf_data': None,
    
    # Original variable: MCF_ID (widget ID)
    'mcf_widget_id': None,
    
    # Original variable: MCF_Channel_List
    'mcf_channel_list': [],
    
    # Original variable: mcf_ext
    'mcf_extension': '',
    
    # Original variable: convert_OD_flag
    'convert_od_flag': False,
    
    # Original variable: MCF_Xcol
    'mcf_x_col': 0,
    
    # Original variable: MCF_Ycol_I
    'mcf_y_col_i': 0,
    
    # Original variable: MCF_Ycol_I0
    'mcf_y_col_i0': 0,
    
    # Original variable: MCF_rows
    'mcf_rows_to_skip': 0,
    
    # Original variable: MCF_lastfile
    'mcf_last_file': '',
    
    # Original variable: MCF_lastrow
    'mcf_last_row': 0
}

# To use this shared state in other modules, import the dictionary:
# from mcf_com import MCF_STATE
#
# Example of accessing a value:
# last_file = MCF_STATE['mcf_last_file']
#
# Example of setting a value:
# MCF_STATE['mcf_x_col'] = 1

if __name__ == "__main__":
    print("--- MCF_STATE Initial Values ---")
    for key, value in MCF_STATE.items():
        print(f"{key}: {value}")
        
    # Demonstrate modifying the state
    MCF_STATE['mcf_last_file'] = 'test.txt'
    MCF_STATE['mcf_x_col'] = 1
    
    print("\n--- MCF_STATE Modified Values ---")
    print(f"mcf_last_file: {MCF_STATE['mcf_last_file']}")
    print(f"mcf_x_col: {MCF_STATE['mcf_x_col']}")
