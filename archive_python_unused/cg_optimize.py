import numpy as np

def cgex_linmin(x, v, func, dfunc, a=None, b=None, **kwargs):
    """
    Example line minimization routine for least squares.
    
    Args:
        x (np.ndarray): Starting point.
        v (np.ndarray): Direction vector.
        func (callable): Objective function.
        dfunc (callable): Gradient function.
        a (np.ndarray): Matrix A for least squares.
        b (np.ndarray): Vector b for least squares.
        
    Returns:
        tuple: (new_x, fmin)
    """
    # Analytical solution for line search in linear least squares
    # Minimize || A(x - lambda*v) - b ||^2
    # Let d = Ax - b, Av = Av
    # Minimize || d - lambda*Av ||^2
    
    if a is None or b is None:
        raise ValueError("Matrix A and vector b are required for cgex_linmin")
        
    d = a @ x - b
    av = a @ v
    
    denom = np.sum(av * av)
    if denom == 0:
        return x, np.sum(d * d)
        
    lambda_val = np.sum(d * av) / denom
    
    new_x = x - lambda_val * v
    
    # Update d for fmin calculation
    d_new = d - lambda_val * av
    fmin = np.sum(d_new * d_new)
    
    return new_x, fmin

def cgex_func(x, a=None, b=None, **kwargs):
    """Example objective function: || Ax - b ||^2"""
    if a is None or b is None: return 0.0
    d = a @ x - b
    return np.sum(d * d)

def cgex_dfunc(x, a=None, b=None, **kwargs):
    """Example gradient function: 2 * A.T @ (Ax - b)"""
    # Note: The IDL code returns A.T @ d, which is half the gradient of ||d||^2.
    # We'll match the IDL logic.
    if a is None or b is None: return np.zeros_like(x)
    d = a @ x - b
    return a.T @ d

def cg_optimize(xstart, func, dfunc, num_iter=100, tolerance=None, 
                linmin=cgex_linmin, a=None, b=None, pos_only=False, 
                limits=None, swap=False, **kwargs):
    """
    Finds the minimum of a user-specified objective function using the 
    conjugate gradient algorithm (Polak-Ribiere variant).
    
    Args:
        xstart (np.ndarray): Starting guess vector.
        func (callable): Objective function.
        dfunc (callable): Gradient function.
        num_iter (int): Maximum number of iterations.
        tolerance (float): Convergence tolerance.
        linmin (callable): Line minimization function.
        a (np.ndarray): Optional matrix A passed to functions.
        b (np.ndarray): Optional vector b passed to functions.
        pos_only (bool): If True, force values to be non-negative.
        limits (list): [min, max] bounds.
        swap (bool): If True, clamp values to limits.
        
    Returns:
        np.ndarray: The solution vector x.
    """
    
    if tolerance is None:
        tolerance = np.sqrt(np.finfo(float).eps)
        
    x = np.array(xstart, dtype=float)
    
    # Initial objective value
    obj_val = func(x, a=a, b=b, **kwargs)
    objective = [obj_val]
    
    # Initial gradient
    g = dfunc(x, a=a, b=b, **kwargs)
    
    # Initial direction
    v = -g
    
    for i in range(num_iter):
        
        # --- Constraints ---
        if pos_only:
            x[x < 0] = 0.0
            
        if limits is not None:
            if not swap:
                # IDL logic: x = min([x, limits(0)]) -> sets upper bound to limits[0]?
                # The IDL code seems to have a bug or specific intent:
                # x = min([x,limits(0)]) -> x elements > limits[0] become limits[0]
                # x = max([x,limits(1)]) -> x elements < limits[1] become limits[1]
                # This implies limits[0] is MAX and limits[1] is MIN?
                # Standard convention is limits=[min, max].
                # Let's assume standard clamping for Python version.
                x = np.clip(x, limits[0], limits[1])
            else:
                # IDL logic for swap:
                # if x < limits(0) then x = limits(0)
                # if x > limits(1) then x = limits(1)
                # This is standard clamping.
                x = np.clip(x, limits[0], limits[1])

        # --- Line Minimization ---
        # Note: linmin returns (new_x, fmin)
        x, fmin = linmin(x, v, func, dfunc, a=a, b=b, **kwargs)
        
        objective.append(fmin)
        
        # Check convergence
        if abs(objective[-1] - objective[-2]) <= tolerance:
            break
            
        # New gradient
        ng = dfunc(x, a=a, b=b, **kwargs)
        
        # Polak-Ribiere Gamma
        # Gamma = sum((ng - g) * ng) / sum(g * g)
        denom = np.sum(g * g)
        if denom == 0:
            gamma = 0
        else:
            gamma = np.sum((ng - g) * ng) / denom
            
        # Update gradient and direction
        g = ng
        v = gamma * v - g
        
    return x

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing cg_optimize ---")
    
    # Problem: Solve Ax = b for x
    # A is 3x2, x is 2x1, b is 3x1
    A_mat = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    true_x = np.array([0.5, 1.5])
    b_vec = A_mat @ true_x
    
    # Initial guess
    x0 = np.array([0.0, 0.0])
    
    print(f"True x: {true_x}")
    print(f"Initial guess: {x0}")
    
    # Run optimization
    # Note: cgex_linmin is specific to least squares with A and b
    result_x = cg_optimize(x0, cgex_func, cgex_dfunc, a=A_mat, b=b_vec)
    
    print(f"Optimized x: {result_x}")
    
    # Verify
    assert np.allclose(result_x, true_x, atol=1e-5)
    print("Test passed.")
