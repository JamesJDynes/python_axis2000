import numpy as np

def spectra(s, info=False, norm=None, labels=None):
    """
    Extracts spectral data from a LabView (SPEM?) data structure.
    
    This function creates a 1D or 2D AXIS-style data structure (dictionary).
    Normalization is performed if an I0 channel exists and is not disabled.
    
    :param s: The input data structure (dictionary) from the data loader.
    :param info: If True, prints a summary of the created spec structure.
    :param norm: If specified, this value is used for normalization. If None,
                 normalization is determined by the data structure.
    :param labels: A list or tuple with [xlabel, ylabel].
    :return: A dictionary representing the extracted spectrum, or 0 on failure.
    """
    
    try:
        summary = s.get('summary', [])
        if not summary or len(summary) < 7:
            if info: print('Summary data missing or incomplete.')
            return 0
            
        nv = summary[3]  # number of independent variables
        nr = summary[6]  # number of spectral regions

        if nr == 0:
            if info: print('No spectral regions')
            return 0

        xlabel = 'x'
        dlabel = s.get('fname', 'Spectrum')
        
        if labels:
            xlabel = labels[0]

        xarr = s.get('x')
        data = s.get('y')
        
        if xarr is None or data is None:
            if info: print("x or y data is missing.")
            return 0

        # Normalization logic
        perform_norm = False
        if norm is None:
            # Auto-detect normalization
            hasvf = s.get('PhiDescr', [])[5] == 2 if len(s.get('PhiDescr', [])) > 5 else False
            yn = s.get('yn')
            
            if hasvf and yn is not None:
                nonzero = np.where(yn != 0)[0]
                numzero = len(yn) - len(nonzero)
                if numzero > 0:
                    print(f"{numzero} zero normalization values")
                
                if len(nonzero) > 0:
                    perform_norm = True
                else:
                    print('Normalization bypassed; all zeroes')
        elif norm: # If norm is explicitly True or a value
            perform_norm = True

        if perform_norm:
            yn = s.get('yn')
            if yn is not None:
                nonzero = np.where(yn != 0)
                data[nonzero] = data[nonzero] / yn[nonzero]
                dlabel += '-norm'
                print('Normalization performed.')
            else:
                print("Normalization channel 'yn' not found.")

        # Check if data is 1D or 2D
        if data.ndim == 2:  # 2D data (e.g., a map)
            yarr = s.get('indvars', [[]])[0]
            ylabel = s.get('indnames', ['y'])[0]
            if labels and len(labels) > 1:
                ylabel = labels[1]
            
            spec = {
                'd': data,
                'x': xarr,
                'y': yarr,
                'dl': dlabel,
                'xl': xlabel,
                'yl': ylabel
            }
            if not perform_norm and 'yn' in s:
                spec['dn'] = s['yn']
                spec['dnl'] = 'i0'
                
        else:  # 1D data
            spec = {
                'd': data,
                'x': xarr,
                'dl': dlabel,
                'xl': xlabel
            }
            if not perform_norm and 'yn' in s:
                spec['dn'] = s['yn']
                spec['dnl'] = 'i0'

        if info:
            print("\n--- Spectrum Structure ---")
            for key, value in spec.items():
                val_info = type(value)
                if isinstance(value, np.ndarray):
                    val_info = f"numpy array, shape={value.shape}"
                print(f"  {key}: {val_info}")
            print("------------------------\n")
            
        return spec

    except (IndexError, KeyError) as e:
        print(f"Error processing data structure: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing 1D Spectrum Extraction ---")
    
    # Dummy 1D data structure
    dummy_1d = {
        'summary': [0, 1, 0, 1, 1, 1, 1],
        'fname': 'test_1d.dat',
        'x': np.linspace(100, 200, 101),
        'y': np.sin(np.linspace(0, 2 * np.pi, 101)),
        'yn': np.ones(101) * 2.0, # Normalization channel
        'PhiDescr': [0,0,0,0,0,2] # hasvf = True
    }
    
    spec_1d = spectra(dummy_1d, info=True, norm=True)
    if spec_1d:
        print(f"1D extraction successful. Data length: {len(spec_1d['d'])}")
        # Check if normalization was applied
        assert np.allclose(spec_1d['d'][0], dummy_1d['y'][0] / 2.0)

    print("\n--- Testing 2D Spectrum Extraction ---")
    
    # Dummy 2D data structure
    dummy_2d = {
        'summary': [0, 1, 0, 2, 1, 1, 1],
        'fname': 'test_2d.dat',
        'x': np.linspace(100, 200, 101),
        'y': np.random.rand(5, 101), # 5 scans of 101 points
        'yn': np.ones((5, 101)),
        'indvars': [np.arange(5)], # The y-axis values
        'indnames': ['Angle'],
        'PhiDescr': [0,0,0,0,0,2]
    }
    
    spec_2d = spectra(dummy_2d, info=True, norm=False)
    if spec_2d:
        print(f"2D extraction successful. Data shape: {spec_2d['d'].shape}")
        assert 'dn' in spec_2d # Check that normalization data is included
