import numpy as np
from scipy.optimize import curve_fit

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ang_funct(angle_deg, const, amplitude, angle_ref_deg):
    """
    Function for non-linear curve fit to angle-dependent linear dichroism.
    
    Args:
        angle_deg (np.ndarray): Input angles in degrees.
        const (float): The constant offset (polarization-independent part).
        amplitude (float): The amplitude of the polarization-dependent part.
        angle_ref_deg (float): The reference angle in degrees.
        
    Returns:
        np.ndarray: The calculated intensity.
    """
    # Convert angles to radians
    angle_rad = np.deg2rad(angle_deg)
    angle_ref_rad = np.deg2rad(angle_ref_deg)
    
    del_ang = angle_rad - angle_ref_rad
    
    # The model: I = const + amplitude * cos^2(angle - angle_ref)
    return const + amplitude * (np.cos(del_ang)**2)

def ax_pol_fit(curv, max_iter=None, param=None, sigma=None, status=None, silent=False, tol=None):
    """
    Fits a curve of I(angle) to the expression for photoexcitation
    polarization dependence using non-linear least squares fitting.
    
    Args:
        curv (np.ndarray): A 2-row array where curv[0,:] are angles (degrees)
                           and curv[1,:] are intensities.
        max_iter (int, optional): Maximum number of iterations. Defaults to 500.
        param (list, optional): Initial guess for parameters [const, amp, angle_ref].
                                If provided, it will be updated with the fit results.
        sigma (list, optional): If provided, will be updated with the standard
                                deviation of the fit parameters.
        status (list, optional): If provided, will be updated with the fit status code.
        silent (bool): If True, do not report results.
        tol (float, optional): The tolerance for convergence. Defaults to 1e-6.
        
    Returns:
        np.ndarray: The fitted Y values corresponding to the input X values.
    """
    
    # Set defaults
    if tol is None: tol = 1e-6
    if max_iter is None: max_iter = 500
    
    # Define default initial parameters if not provided
    if param is None:
        initial_params = [0.5, 0.5, 90.0]
    else:
        initial_params = param

    # Extract X and Y data from the input array
    x_data = curv[0, :]
    y_data = curv[1, :]
    
    try:
        # Use scipy.optimize.curve_fit for non-linear least squares
        popt, pcov = curve_fit(
            f=ang_funct,
            xdata=x_data,
            ydata=y_data,
            p0=initial_params,
            maxfev=max_iter, # maxfev is equivalent to max_iter
            ftol=tol,
            xtol=tol
        )
        
        # Fit was successful
        fit_status = 0
        
        # Update output parameters if the lists were provided
        if param is not None and isinstance(param, list):
            param[:] = popt.tolist()
            
        if sigma is not None and isinstance(sigma, list):
            # The diagonal of the covariance matrix gives the variance of the parameters.
            # Standard deviation is the square root of the variance.
            sigma[:] = np.sqrt(np.diag(pcov)).tolist()
            
    except RuntimeError:
        # This typically means the fit did not converge
        fit_status = 2 # non-convergent
        popt = initial_params # Return initial guess on failure
        print("Warning: Fit did not converge.")
        
    except Exception as e:
        fit_status = 1 # divergent or other error
        popt = initial_params
        print(f"An error occurred during fitting: {e}")

    if status is not None and isinstance(status, list):
        status[:] = [fit_status]

    # Report results if not silent
    if not silent:
        status_map = {0: 'successful fit', 1: 'divergent fit', 2: 'non-convergent'}
        axis_log(status_map.get(fit_status, 'unknown status'))
        axis_log(f'Constant  = {popt[0]}')
        axis_log(f'Amplitude = {popt[1]}')
        axis_log(f'Ref_angle = {popt[2]}')

    # Calculate the fitted curve using the best-fit parameters
    y_fit = ang_funct(x_data, *popt)
    
    return y_fit

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_pol_fit ---")
    
    # 1. Create synthetic data based on the model
    true_params = [1.0, 0.5, 45.0] # [const, amp, angle_ref]
    angles = np.linspace(0, 180, 20)
    
    # Generate perfect data
    perfect_y = ang_funct(angles, *true_params)
    
    # Add some noise
    noise = np.random.normal(0, 0.02, angles.shape)
    noisy_y = perfect_y + noise
    
    # Format data for the function
    curv_data = np.vstack([angles, noisy_y])
    
    # 2. Run the fit
    initial_guess = [0.8, 0.4, 60.0]
    fit_sigma = []
    fit_status = []
    
    print(f"Initial Guess: {initial_guess}")
    
    y_fitted = ax_pol_fit(
        curv_data,
        param=initial_guess, # This list will be updated in place
        sigma=fit_sigma,
        status=fit_status
    )
    
    # 3. Print and verify results
    print("\n--- Fit Results ---")
    print(f"Fit Status: {fit_status[0]}")
    print(f"Fit Parameters (const, amp, angle_ref): {initial_guess}")
    print(f"Standard Deviations: {fit_sigma}")
    
    # Check if the fit is close to the true parameters
    assert np.allclose(initial_guess, true_params, atol=0.1)
    print("\nTest passed: Fit parameters are close to true values.")
    
    # 4. Optional: Plot the results
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 6))
        plt.plot(angles, noisy_y, 'o', label='Noisy Data')
        plt.plot(angles, perfect_y, 'k--', label='True Curve')
        plt.plot(angles, y_fitted, 'r-', lw=2, label='Fitted Curve')
        plt.xlabel("Angle (degrees)")
        plt.ylabel("Intensity")
        plt.title("Polarization Fit Test")
        plt.legend()
        plt.grid(True)
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Cannot display plot.")
