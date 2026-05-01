import numpy as np
import os
from ax_csv_save import save_as_csv
from spc_load import spc_load
import ax_file_load

def verify_csv_load():
    print("--- Verifying CSV Loading Fixes ---")
    
    # 1. Create a dummy CSV spectrum
    test_file = "verify_bugfix.csv"
    data = {
        't': '1d',
        'x': np.array([280.0, 281.0, 282.0]),
        'd': np.array([1.0, 5.0, 2.0]),
        'xl': 'Energy',
        'yl': 'Intensity',
        'dl': 'BugFix Test'
    }
    save_as_csv(data, filename=test_file, header_text="Test metadata")
    
    # 2. Test standard spc_load (from spc_load.py)
    print("\nTesting spc_load.py:")
    res_spc = spc_load(filename=test_file, silent=True)
    if res_spc and len(res_spc['x']) == 3:
        print("SUCCESS: spc_load.py correctly parsed the CSV.")
        print(f"X: {res_spc['x']}")
        print(f"D: {res_spc['d']}")
    else:
        print("FAILURE: spc_load.py failed to parse the CSV.")
    
    # 3. Test ax_file_load's internal spc_load
    print("\nTesting ax_file_load.spc_load:")
    # We should use skip=0 because headers are now comments (#)
    try:
        res_afil = ax_file_load.spc_load(file=test_file, xcol=1, ycol=2, skip=0)
        if res_afil and len(res_afil['x']) == 3:
            print("SUCCESS: ax_file_load.spc_load correctly parsed the CSV with auto-delimiter.")
        else:
            print("FAILURE: ax_file_load.spc_load failed or returned incorrect data.")
    except Exception as e:
        print(f"FAILURE: ax_file_load.spc_load raised an error: {e}")

    # 4. Test skip rows manually (e.g. if user insisted on skipping 6 rows)
    # This should still work if skip is correct.
    
    # Cleanup
    if os.path.exists(test_file):
        os.remove(test_file)
        print(f"\nCleaned up {test_file}")

if __name__ == "__main__":
    verify_csv_load()
