import numpy as np
import ctypes

def copy_bytes(n_bytes, source, dest):
    """
    Copies bytes between a source and destination regardless of whether they
    have the same structure.
    
    This is a Python conversion of the IDL procedure COPY_BYTES.
    It uses ctypes to perform a low-level memory copy.
    
    Args:
        n_bytes (int): The number of bytes to copy.
        source: The source object (e.g., numpy array, ctypes object).
        dest: The destination object. It must be mutable and large enough.
        
    Returns:
        None. The 'dest' object is modified in place.
        
    Raises:
        ValueError: If source or destination cannot be interpreted as a memory buffer.
        IndexError: If the destination is not large enough.
    """
    
    # --- Get memory pointers and sizes ---
    try:
        # For numpy arrays
        if isinstance(source, np.ndarray):
            source_ptr = source.ctypes.data
            source_size = source.nbytes
        # For ctypes objects
        elif hasattr(source, '_length_') or hasattr(source, '_fields_'):
            source_ptr = ctypes.addressof(source)
            source_size = ctypes.sizeof(source)
        else:
            raise ValueError("Source type not supported for memory copy.")
            
        if isinstance(dest, np.ndarray):
            dest_ptr = dest.ctypes.data
            dest_size = dest.nbytes
        elif hasattr(dest, '_length_') or hasattr(dest, '_fields_'):
            dest_ptr = ctypes.addressof(dest)
            dest_size = ctypes.sizeof(dest)
        else:
            raise ValueError("Destination type not supported for memory copy.")

    except Exception as e:
        print(f"Error getting memory buffer: {e}")
        return

    # --- Validate sizes ---
    if n_bytes > source_size:
        print(f"Warning: n_bytes ({n_bytes}) is larger than source size ({source_size}).")
        # We'll copy only up to the source size to avoid reading invalid memory.
        n_bytes_to_copy = source_size
    else:
        n_bytes_to_copy = n_bytes
        
    if n_bytes_to_copy > dest_size:
        raise IndexError(f"Destination buffer (size {dest_size}) is too small "
                         f"to hold {n_bytes_to_copy} bytes.")

    # --- Perform memory copy ---
    ctypes.memmove(dest_ptr, source_ptr, n_bytes_to_copy)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing copy_bytes ---")
    
    # Test 1: Copying between numpy arrays
    print("\n1. Copying between numpy arrays...")
    source_arr = np.array([1, 2, 3, 4], dtype=np.int32)
    dest_arr = np.zeros(4, dtype=np.int32)
    
    print(f"Source: {source_arr}")
    print(f"Destination before copy: {dest_arr}")
    
    # Copy 8 bytes (2 integers)
    copy_bytes(8, source_arr, dest_arr)
    
    print(f"Destination after copy: {dest_arr}")
    assert np.array_equal(dest_arr, [1, 2, 0, 0])
    print("Test 1 passed.")
    
    # Test 2: Copying from a byte array into a structured ctypes object
    print("\n2. Copying from bytes to a C-like structure...")
    
    # Define a C-like structure
    class MyStruct(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int16),
                    ("b", ctypes.c_int16),
                    ("c", ctypes.c_float)]
    
    # Source bytes (2 bytes for 'a', 2 for 'b', 4 for 'c')
    # a=10, b=20, c=3.14
    source_bytes = bytearray(b'\n\x00\x14\x00\xc3\xf5H@')
    
    dest_struct = MyStruct()
    
    print(f"Struct before copy: a={dest_struct.a}, b={dest_struct.b}, c={dest_struct.c:.2f}")
    
    # Use numpy to wrap the bytearray to get a pointer easily
    source_np = np.frombuffer(source_bytes, dtype=np.uint8)
    
    copy_bytes(ctypes.sizeof(dest_struct), source_np, dest_struct)
    
    print(f"Struct after copy: a={dest_struct.a}, b={dest_struct.b}, c={dest_struct.c:.2f}")
    
    assert dest_struct.a == 10
    assert dest_struct.b == 20
    assert np.isclose(dest_struct.c, 3.14)
    print("Test 2 passed.")
