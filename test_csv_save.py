import numpy as np
import os
from ax_csv_save import save_as_csv

def test_csv_save():
    print("--- Testing ax_csv_save ---")
    
    # Create dummy spectrum data
    x = np.linspace(280, 290, 10)
    d = np.sin(x - 280) * 100
    
    data = {
        't': '1d',
        'x': x,
        'd': d,
        'xl': 'Energy (eV)',
        'yl': 'Intensity (counts)',
        'dl': 'Test Spectrum'
    }
    
    test_filename = "test_spectrum_export.csv"
    header_text = "Analysis: Principle Component Analysis\nRegion: Carbon K-edge"
    
    # Save to CSV
    saved_path = save_as_csv(data, filename=test_filename, header_text=header_text)
    
    if saved_path and os.path.exists(saved_path):
        print(f"File created: {saved_path}")
        
        # Verify content
        print("\n--- File Content Preview ---")
        with open(saved_path, 'r') as f:
            lines = f.readlines()
            for line in lines[:10]: # Show first 10 lines
                print(line.strip())
        
        # Cleanup
        # os.remove(saved_path)
        # print(f"\nCleaned up {saved_path}")
    else:
        print("Error: CSV file was not created.")

if __name__ == "__main__":
    test_csv_save()
