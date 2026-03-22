import h5py

filename = 'X:/operations/STXM-data/ASTXM_upgrade_tmp/2026/2026_02/2026-02-24/A260224036/A260224036.hdf5'

def print_name(name, node):
    if isinstance(node, h5py.Dataset):
        print(f"{name} (Dataset, shape={node.shape})")
    else:
        print(f"{name} (Group)")

try:
    with h5py.File(filename, 'r') as f:
        print("--- HDF5 Tree ---")
        f.visititems(print_name)
except Exception as e:
    print(f"Error reading file: {e}")
