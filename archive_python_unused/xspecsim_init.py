import os
import glob

# Placeholder for common blocks or global state
try:
    from xspecsim_com import XAS_SIM_STATE
    from axis_com import AXIS_STATE
except ImportError:
    XAS_SIM_STATE = {}
    AXIS_STATE = {}

# --- Placeholder functions ---
def ax_sep():
    """Returns the OS-specific path separator."""
    return os.sep

def xspecsim_init(file=None):
    """
    Reads the configuration file for XSpecSim.
    """
    # --- Initialize Paths ---
    code_path = AXIS_STATE.get('CodePath', 'C:\\aXis2000\\')
    if file is None:
        file = 'AAData' + ax_sep()

    initfile = os.path.join(code_path, file, 'AA_Init.ini')
    sf_path = os.path.join(code_path, 'sfdata' + ax_sep())

    # --- Read .ini file ---
    if os.path.exists(initfile):
        try:
            with open(initfile, 'r') as f:
                lines = [line.strip() for line in f.readlines()]
                XAS_SIM_STATE['Curdat'] = int(lines[0])
                XAS_SIM_STATE['Curen'] = int(lines[1])
                XAS_SIM_STATE['saveSF'] = int(lines[2])
                XAS_SIM_STATE['BasePath'] = lines[3]
                XAS_SIM_STATE['sf_Path'] = lines[4]
        except (IOError, IndexError, ValueError) as e:
            print(f"Error reading {initfile}: {e}")
    else:
        print(f"Warning: {initfile} not found. Using defaults.")

    # --- Find Data Files (*.aah) ---
    data_search_path = os.path.join(code_path, file, '*.aah')
    eFileList = glob.glob(data_search_path)

    datafiles = []
    datapaths = []
    if eFileList:
        for aah_file in sorted(eFileList):
            try:
                with open(aah_file, 'r') as f:
                    first_line = f.readline().strip()
                    datafiles.append(first_line)
                    datapaths.append(aah_file)
            except IOError as e:
                print(f"Could not read {aah_file}: {e}")

    XAS_SIM_STATE['datafiles'] = datafiles
    XAS_SIM_STATE['datapaths'] = datapaths

    # --- Find Energy Files (*.enf) ---
    energy_search_path = os.path.join(code_path, file, '*.enf')
    eFileList = glob.glob(energy_search_path)

    enfiles = []
    enpaths = []
    if eFileList:
        for enf_file in sorted(eFileList):
            try:
                with open(enf_file, 'r') as f:
                    first_line = f.readline().strip()
                    # Original IDL: strmid(test[0],14,strlen(test)-14)
                    # This skips the first 14 characters.
                    enfiles.append(first_line[14:])
                    enpaths.append(enf_file)
            except IOError as e:
                print(f"Could not read {enf_file}: {e}")

    XAS_SIM_STATE['enfiles'] = enfiles
    XAS_SIM_STATE['enpaths'] = enpaths

if __name__ == "__main__":
    # --- Test Harness ---
    import shutil
    print("--- Testing xspecsim_init ---")

    # Create dummy directory and files
    test_dir = "test_config"
    aadata_dir = os.path.join(test_dir, "AAData")
    os.makedirs(aadata_dir, exist_ok=True)

    # Dummy AA_Init.ini
    with open(os.path.join(aadata_dir, "AA_Init.ini"), "w") as f:
        f.write("1\n2\n0\n/base/path\n/sf/path\n")
        
    # Dummy .aah files
    with open(os.path.join(aadata_dir, "data1.aah"), "w") as f:
        f.write("Component A\n")
    with open(os.path.join(aadata_dir, "data2.aah"), "w") as f:
        f.write("Component B\n")

    # Dummy .enf files
    with open(os.path.join(aadata_dir, "energy1.enf"), "w") as f:
        f.write("Energy Range: Low\n") # 14+ chars

    # Set CodePath for test
    AXIS_STATE['CodePath'] = test_dir + os.sep

    # Run the function
    xspecsim_init()

    # Verification
    print("\nVerifying state...")
    assert XAS_SIM_STATE['Curdat'] == 1
    assert len(XAS_SIM_STATE['datafiles']) == 2
    assert XAS_SIM_STATE['datafiles'][0] == "Component A"
    assert len(XAS_SIM_STATE['enfiles']) == 1
    assert XAS_SIM_STATE['enfiles'][0] == "Low"

    print("Test passed.")

    # Cleanup
    shutil.rmtree(test_dir)

    print("\nTest complete.")
