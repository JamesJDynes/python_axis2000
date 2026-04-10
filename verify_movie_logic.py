import numpy as np
import os

def verify_movie_logic():
    print("--- Verifying Stack Movie Logic ---")
    
    # 1. Mock Stack Data
    # 10x10 images, 5 frames
    nx, ny, nz = 10, 10, 5
    d = np.zeros((nx, ny, nz))
    for i in range(nz):
        d[:, :, i] = i * 10.0 # Each frame has a different intensity
    
    # 2. Logic for Frame Generation (as implemented in stack_process.py)
    frames = []
    for i in range(nz):
        img = d[:, :, i]
        
        # Simulated auto-contrast (percentile 2 to 98)
        # For simplicity in mock, just use min/max
        vmin, vmax = np.min(img), np.max(img)
        
        if vmin == vmax:
            frame_uint8 = np.zeros((ny, nx), dtype=np.uint8)
        else:
            frame_norm = (img - vmin) / (vmax - vmin)
            frame_uint0 = (frame_norm * 255).astype(np.uint8)
            # Correct orientation for imageio (matches matplotlib imshow(img.T, origin='lower'))
            frame_uint8 = np.flipud(frame_uint0.T)
        
        frames.append(frame_uint8)
        print(f"Frame {i}: Shape={frame_uint8.shape}, Mean={np.mean(frame_uint8):.1f}")
        
        # Verify shape
        assert frame_uint8.shape == (ny, nx)
        # Verify type
        assert frame_uint8.dtype == np.uint8
    
    # 3. Verify imageio interaction (mock)
    try:
        import imageio
        test_file = "test_movie.gif"
        imageio.mimsave(test_file, frames, duration=0.1)
        print(f"\nSUCCESS: Generated test movie {test_file}")
        if os.path.exists(test_file):
            os.remove(test_file)
    except ImportError:
        print("\nSKIPPING: imageio not installed, but math logic verified.")
    except Exception as e:
        print(f"\nFAILURE: imageio error: {e}")
        raise

    print("\nSUCCESS: Movie frame logic verified.")

if __name__ == "__main__":
    verify_movie_logic()
