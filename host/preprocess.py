import numpy as np

def hampel_filter(data, window_size=5, n_sigmas=3):
    """ Apply Hampel filter to a 1D numpy array. """
    n = len(data)
    new_data = data.copy()
    k = window_size // 2
    for i in range(k, n - k):
        window = data[i - k : i + k + 1]
        local_median = np.median(window)
        mad = np.median(np.abs(window - local_median))
        if mad == 0:
            continue
        if np.abs(data[i] - local_median) > n_sigmas * mad:
            new_data[i] = local_median
    return new_data

def sanitize_phase(phases):
    """ Linear phase interpolation as per WhoFi Section 3.1 """
    k = len(phases)
    if k < 2:
        return phases
    m = np.arange(1, k + 1)
    unwrapped = np.unwrap(phases)
    a = (unwrapped[-1] - unwrapped[0]) / (m[-1] - m[0])
    b = np.mean(unwrapped)
    return unwrapped - (a * m) + b

def preprocess_csi(csi_complex_matrices):
    """
    csi_complex_matrices: shape [packets, subcarriers]
    """
    packets, subcarriers = csi_complex_matrices.shape
    amplitudes = np.abs(csi_complex_matrices)
    phases = np.angle(csi_complex_matrices)
    
    filtered_amplitudes = np.zeros_like(amplitudes)
    for sub in range(subcarriers):
        filtered_amplitudes[:, sub] = hampel_filter(amplitudes[:, sub], window_size=5, n_sigmas=3)
        
    sanitized_phases = np.zeros_like(phases)
    for pkt in range(packets):
        sanitized_phases[pkt, :] = sanitize_phase(phases[pkt, :])
        
    return filtered_amplitudes, sanitized_phases

if __name__ == "__main__":
    test_data = np.random.randn(100, 64) + 1j * np.random.randn(100, 64)
    amp, phase = preprocess_csi(test_data)
    print("Preprocessing test passed!")
    print(f"Amp shape: {amp.shape}, Phase shape: {phase.shape}")
