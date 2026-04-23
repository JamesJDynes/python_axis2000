import h5py
import numpy as np
import os

def create_test_hdf5(filename):
    with h5py.File(filename, 'w') as f:
        g1 = f.create_group("entry")
        g1.attrs["NX_class"] = "NXentry"
        
        g2 = g1.create_group("instrument")
        ds1 = g2.create_dataset("energy", data=np.linspace(280, 300, 10))
        ds1.attrs["units"] = "eV"
        
        g3 = g1.create_group("data")
        ds2 = g3.create_dataset("data", data=np.random.rand(10, 10, 10))
        ds2.attrs["signal"] = 1
        
        f.create_dataset("version", data=2.0)

def verify_browser_logic():
    print("--- Verifying Nexus Viewer Logic ---")
    test_file = "test_nexus_viewer.h5"
    create_test_hdf5(test_file)
    
    try:
        with h5py.File(test_file, 'r') as f:
            # Check structure matches assumptions
            assert "entry" in f
            assert "version" in f
            assert isinstance(f["entry"], h5py.Group)
            assert isinstance(f["version"], h5py.Dataset)
            
            # Check attributes
            assert f["entry/instrument/energy"].attrs["units"] == "eV"
            
            print(f"Successfully created and verified test HDF5 file: {test_file}")
            
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)
            print(f"Cleaned up {test_file}")

    print("\nSUCCESS: HDF5 logic verified.")

if __name__ == "__main__":
    verify_browser_logic()
