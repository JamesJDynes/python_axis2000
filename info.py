def info(s):
    """
    Prints a summary of a LabVIEW XPS data file structure read by loadgen.
    This is a conversion of the IDL procedure info.pro.
    
    :param s: A dictionary representing the data structure.
    """
    if not isinstance(s, dict):
        print("Error: Input must be a dictionary.")
        return
        
    try:
        print('=======')
        
        # In Python, we can inspect the dictionary directly.
        # The original 'help, /struct, s' is like printing the keys and types.
        # We can achieve something similar by iterating through the items.
        # for key, value in s.items():
        #     print(f"Key: {key}, Type: {type(value)}")
        
        print('-------')
        
        print(f"File Loaded: {s.get('fname', 'N/A')}")
        
        summary = s.get('summary', [])
        if len(summary) > 6:
            print(f"# Cycles= {summary[1]}")
            
            ni = summary[3]
            print(f"# Indvars= {ni}")
            if ni > 0:
                indnames = s.get('indnames', [])
                for i in range(min(ni, len(indnames))):
                    print(f"  {i}> {indnames[i]}")
            
            nd = summary[4]
            print(f"# Single Shots= {nd}")
            if nd > 0:
                singlenames = s.get('singlenames', [])
                for i in range(min(nd, len(singlenames))):
                    print(f"  {i + ni}> {singlenames[i]}")
            
            nn = summary[5]
            print(f"# Norm. Columns= {nn}")
            if nn > 0:
                normnames = s.get('normnames', [])
                for i in range(min(nn, len(normnames))):
                    print(f"  {i + ni + nd}> {normnames[i]}")
            
            nr = summary[6]
            print(f"# of spectral regions= {nr}")
            if nr > 0:
                phi_descr = s.get('PhiDescr', [])
                if len(phi_descr) > 5:
                    hasvf = (phi_descr[5] == 2)
                    vf_str = '' if hasvf else 'NO '
                    print(f"{vf_str}V-F data found.")
        else:
            print("Summary data not found or incomplete.")
            
        print('=======')
        
    except (IndexError, TypeError) as e:
        print(f"An error occurred while processing the data structure: {e}")
        print("The provided dictionary may not have the expected format.")

if __name__ == "__main__":
    # Create a dummy data structure for testing
    dummy_data = {
        'fname': 'test_file.xps',
        'summary': [0, 5, 0, 2, 3, 1, 4], # Placeholder values
        'indnames': ['Energy', 'Angle'],
        'singlenames': ['Time', 'Temp', 'Pressure'],
        'normnames': ['I0'],
        'PhiDescr': [0, 0, 0, 0, 0, 2] # hasvf = True
    }
    
    print("--- Testing with valid data ---")
    info(dummy_data)
    
    print("\n--- Testing with incomplete data ---")
    info({'fname': 'incomplete.xps'})
