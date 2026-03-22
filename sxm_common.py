# sxm_common.py
# Converted from sxm_common.pro
# This file defines a shared state dictionary for NSLS cryo-STXM data handling,
# mimicking the IDL COMMON block 'Sxm_common'.

SXM_COMMON_STATE = {
    'sxm_strlen': 0,
    'sxm_par': None
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- SXM_COMMON_STATE Initial Values ---")
    import json
    print(json.dumps(SXM_COMMON_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    SXM_COMMON_STATE['sxm_strlen'] = 100
    SXM_COMMON_STATE['sxm_par'] = {'param1': 1, 'param2': 2.5}
    
    print("\n--- SXM_COMMON_STATE Modified Values ---")
    print(f"sxm_strlen: {SXM_COMMON_STATE['sxm_strlen']}")
    print(f"sxm_par: {SXM_COMMON_STATE['sxm_par']}")
    
    # Verification
    assert SXM_COMMON_STATE['sxm_strlen'] == 100
    assert isinstance(SXM_COMMON_STATE['sxm_par'], dict)
    
    print("\nTest passed.")
