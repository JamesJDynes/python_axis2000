import numpy as np

# Placeholder for common blocks or global state
# In Python, we'd pass this data explicitly or use a class.
# For this conversion, we'll define it globally as it was in the IDL common block.
XSpecSim_State = {
    'aadata': [] # This would be populated with the amino acid data
}

def extrapolate_aa(en):
    """
    Interpolates amino acid spectral data onto a new energy scale.
    
    This function projects spectra into whatever energy scale is requested.
    It is a Python conversion of the IDL function ExtrapolateAA.
    
    Args:
        en (np.ndarray): The new array of energies to interpolate onto.
        
    Returns:
        list: A list of dictionaries, where each dictionary contains the
              interpolated data for an amino acid. Returns an empty list
              if the source data is not available.
    """
    
    # Get the source amino acid data from the global state
    aadata = XSpecSim_State.get('aadata')
    
    if not aadata:
        print("Error: Amino acid source data (aadata) not found.")
        return []
        
    print('Interpolating amino acid data...')
    
    aa_mod_data = []
    
    for i in range(len(aadata)):
        source_record = aadata[i]
        
        # Extract source data, ensuring it's properly sized
        # IDL: ans(0,*)=aadata[i].energies[0:aadata[i].cSize-1]
        c_size = source_record.get('cSize', len(source_record.get('energies', [])))
        
        source_energies = np.array(source_record.get('energies', []))[:c_size]
        source_data = np.array(source_record.get('data', []))[:c_size]
        
        if len(source_energies) == 0:
            print(f"Warning: No energy data for {source_record.get('name', 'Unknown')}")
            # Create a placeholder with zeros
            interpolated_data = np.zeros_like(en)
        else:
            # Interpolate the data onto the new energy axis 'en'
            # np.interp handles extrapolation by clamping to edge values, which is a safe default.
            interpolated_data = np.interp(en, source_energies, source_data)
        
        # Create the new record
        new_record = {
            'Name': source_record.get('name', ''),
            'Letter': source_record.get('letter', ''),
            'Formula': source_record.get('formula', ''),
            'Energies': en,
            'Data': interpolated_data
        }
        
        aa_mod_data.append(new_record)
        
    print('Extrapolation complete.')
    
    # The original function returns 1, but it's more Pythonic to return the data
    # or a status. Here, we'll modify the global state and return the data.
    XSpecSim_State['AAmodData'] = aa_mod_data
    
    return aa_mod_data

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing extrapolate_aa ---")
    
    # 1. Setup dummy source data in the global state
    XSpecSim_State['aadata'] = [
        {
            'name': 'Alanine',
            'letter': 'A',
            'formula': 'C3H7NO2',
            'cSize': 5,
            'energies': [280, 285, 290, 295, 300],
            'data': [0.1, 0.5, 1.0, 0.4, 0.2]
        },
        {
            'name': 'Glycine',
            'letter': 'G',
            'formula': 'C2H5NO2',
            'cSize': 4,
            'energies': [282, 286, 288, 292],
            'data': [0.2, 0.8, 0.9, 0.3]
        }
    ]
    
    # 2. Define the new energy axis
    new_energies = np.linspace(275, 305, 31)
    
    # 3. Run the function
    interpolated_data = extrapolate_aa(new_energies)
    
    # 4. Verify the results
    if interpolated_data:
        print(f"\nSuccessfully processed {len(interpolated_data)} records.")
        
        # Check the first record (Alanine)
        alanine_data = interpolated_data[0]
        print(f"Alanine data interpolated to {len(alanine_data['Energies'])} points.")
        
        # Check a specific point. At 287.5 (midway between 285 and 290),
        # the value should be the average of 0.5 and 1.0, which is 0.75.
        # Let's find the index for 287.5 in our new energy axis.
        idx_287_5 = np.where(np.isclose(new_energies, 287.5))[0][0]
        
        print(f"Value at 287.5 eV: {alanine_data['Data'][idx_287_5]:.3f} (Expected: ~0.75)")
        assert np.isclose(alanine_data['Data'][idx_287_5], 0.75)
        
        # Check extrapolation (clamping)
        # At 275 (below the start), value should be same as at 280 (0.1)
        print(f"Value at 275.0 eV: {alanine_data['Data'][0]:.3f} (Expected: 0.1)")
        assert np.isclose(alanine_data['Data'][0], 0.1)
        
        print("Test passed.")
    else:
        print("Test failed.")
