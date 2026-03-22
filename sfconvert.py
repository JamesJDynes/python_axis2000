import numpy as np

def genextrap(En, Data):
    """
    Interpolates the SF (Scattering Factor) data onto the same energy scale
    as the sample data. This is a Python equivalent of the 'genextrap'
    function mentioned in the original IDL code.
    
    :param En: The target energy scale (from the sample).
    :param Data: The source SF data, assumed to be a 2D array where
                 Data[0,:] is energy and Data[1,:] is intensity.
    :return: The interpolated SF intensity data on the new energy scale.
    """
    # np.interp(target_x, source_x, source_y)
    return np.interp(En, Data[0, :], Data[1, :])

def sf_convert(sample, sf_data):
    """
    Calculates the OD1 (Optical Density for 1nm thickness) spectrum of a compound
    by fitting the experimental OD data to a theoretical SF data curve.
    
    This is a conversion of the IDL function SFConvert.
    
    :param sample: A 2D numpy array [2, n_points] containing the experimental
                   spectrum (energy and OD).
    :param sf_data: A 2D numpy array [2, n_points] containing the theoretical
                    SF data (energy and calculated intensity).
    :return: A 1D numpy array of the converted OD1 data, or None on error.
    """
    if sample.shape[0] != 2 or sf_data.shape[0] != 2:
        print("Error: Input data must be 2D arrays of shape (2, n).")
        return None
        
    # Interpolate SF data to the sample's energy scale
    sf_use = genextrap(En=sample[0, :], Data=sf_data)
    
    # Assemble arrays for linear regression using pre-edge and post-edge regions.
    # The original code uses the first 10 and last 5 points.
    
    # Ensure we don't try to grab more points than exist
    num_points = sample.shape[1]
    if num_points < 15:
        print("Error: Not enough data points for fitting (requires at least 15).")
        return None
        
    # QarrX will be the experimental data (independent variable)
    # QarrY will be the theoretical data (dependent variable)
    q_arr_x = np.concatenate((sample[1, 0:10], sample[1, -5:]))
    q_arr_y = np.concatenate((sf_use[0:10], sf_use[-5:]))
    
    # Perform a linear fit: QarrY = Slope * QarrX + Const
    # np.polyfit returns coefficients in descending order: [slope, const]
    try:
        slope, const = np.polyfit(q_arr_x, q_arr_y, 1)
    except np.linalg.LinAlgError as e:
        print(f"Error during linear fit: {e}")
        return None
        
    print(f"Fit result: Slope = {slope}, Intercept = {const}")
    
    # Apply the transformation to the entire sample spectrum
    # This scales the experimental data to match the theoretical OD1 scale.
    ans = sample[1, :] * slope + const
    
    return ans

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Running SFConvert Test ---")
    
    # Create dummy sample data (e.g., a noisy, scaled version of a known function)
    sample_energy = np.linspace(100, 1000, 100)
    true_signal = 1.5 * (1 - np.exp(-sample_energy / 300)) # A function that rises and flattens
    sample_od = true_signal * 0.8 + 0.1 + np.random.normal(0, 0.02, 100) # Scaled, offset, and with noise
    
    sample_data = np.vstack([sample_energy, sample_od])
    
    # Create dummy theoretical SF data (the "true" function on a different energy grid)
    sf_energy = np.linspace(50, 1200, 200)
    sf_intensity = 1.5 * (1 - np.exp(-sf_energy / 300))
    
    sf_data_array = np.vstack([sf_energy, sf_intensity])
    
    # Run the conversion
    converted_od1 = sf_convert(sample=sample_data, sf_data=sf_data_array)
    
    if converted_od1 is not None:
        print("\nConversion successful.")
        
        # For visualization, you can use matplotlib
        try:
            import matplotlib.pyplot as plt
            
            plt.figure(figsize=(10, 6))
            plt.title("SFConvert Test")
            plt.plot(sample_energy, sample_od, 'b.', label='Original Sample OD (Noisy/Scaled)')
            plt.plot(sf_energy, sf_intensity, 'k-', label='Theoretical SF Data (OD1)')
            plt.plot(sample_energy, converted_od1, 'r--', label='Converted OD1 Spectrum')
            plt.xlabel("Energy")
            plt.ylabel("Intensity / OD")
            plt.legend()
            plt.grid(True)
            plt.show()
            
        except ImportError:
            print("\nMatplotlib not found. Cannot plot results.")
            print("Original OD (first 5 pts):", sample_od[:5])
            print("Converted OD1 (first 5 pts):", converted_od1[:5])
    else:
        print("\nConversion failed.")
