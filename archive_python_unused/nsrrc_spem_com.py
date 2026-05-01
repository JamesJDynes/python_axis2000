# nsrrc_spem_com.py
# Converted from nsrrc_spem_com.pro
# This file defines a shared state dictionary for the NSRRC SPEM GUI,
# mimicking the IDL COMMON block 'SPEM_EVENT'.

SPEM_STATE = {
    # Top-level widget ID
    'SPEM_ID': None,
    
    # Main data structure or widget ID
    'NSRRC_SPEM': None,
    
    # Current path
    'SPEM_path': '',
    
    # Last file accessed
    'SPEM_lastfile': '',
    
    # Currently selected image index or data
    'SPEM_image': None,
    
    # List of available gratings
    'SPEM_grating_list': [],
    
    # Currently selected grating
    'SPEM_grating': '',
    
    # Binding Energy
    'SPEM_BE': 0.0,
    
    # Photon Energy
    'SPEM_photon_energy': 0.0,
    
    # Channel 0 value (purpose unclear from context)
    'SPEM_ch_0': 0.0,
    
    # Kinetic Energy step
    'SPEM_KE_step': 0.0
}

if __name__ == "__main__":
    print("--- SPEM_STATE Initial Values ---")
    for key, value in SPEM_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    SPEM_STATE['SPEM_path'] = '/data/nsrrc_spem/'
    SPEM_STATE['SPEM_photon_energy'] = 700.0
    SPEM_STATE['SPEM_grating'] = '1200l/mm'
    
    print("\n--- SPEM_STATE Modified Values ---")
    print(f"SPEM_path: {SPEM_STATE['SPEM_path']}")
    print(f"SPEM_photon_energy: {SPEM_STATE['SPEM_photon_energy']}")
    print(f"SPEM_grating: {SPEM_STATE['SPEM_grating']}")
