# ax_conc_calc_com.py
# Converted from ax_conc_calc_com.pro
# This file defines a shared state dictionary for the concentration calculator,
# mimicking the IDL COMMON block 'AX_CONC_CALC_EVENT'.

AX_CONC_CALC_STATE = {
    # ID of ax_conc_calc widget
    'ax_conc_calc_id': None,
    
    # solution concentration (mol/L)
    'conc': 0.0,
    
    # solute thickness (nm)
    'solute_t': 0.0,
    
    # solute density (g/cc)
    'solute_d': 1.0,
    
    # solute MW (g/mol)
    'solute_mw': 100.0,
    
    # water thickness (um)
    'water_t': 1.0
}

# To use this shared state in other modules, import the dictionary:
# from ax_conc_calc_com import AX_CONC_CALC_STATE
#
# Example of accessing a value:
# concentration = AX_CONC_CALC_STATE['conc']
#
# Example of setting a value:
# AX_CONC_CALC_STATE['solute_mw'] = 150.0

if __name__ == "__main__":
    print("--- AX_CONC_CALC_STATE Initial Values ---")
    for key, value in AX_CONC_CALC_STATE.items():
        print(f"{key}: {value}")
        
    # Demonstrate modifying the state
    AX_CONC_CALC_STATE['conc'] = 0.5
    
    print("\n--- AX_CONC_CALC_STATE Modified Values ---")
    print(f"conc: {AX_CONC_CALC_STATE['conc']}")
