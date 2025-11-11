import numpy as np

class ChannelModels:
    @staticmethod
    def awgn_channel(signal, snr_db):
        """Add Additive White Gaussian Noise to signal"""
        signal_power = np.mean(np.abs(signal)**2)
        snr_linear = 10**(snr_db / 10)
        noise_power = signal_power / snr_linear
        noise = np.sqrt(noise_power/2) * (np.random.randn(len(signal)) + 
                                        1j * np.random.randn(len(signal)))
        return signal + noise
    
    @staticmethod
    def multipath_channel(signal, delays=[0, 2, 5], powers=[0, -3, -6]):
        """
        Simple multipath channel - more reliable than Rayleigh
        """
        output_signal = np.zeros_like(signal, dtype=complex)
        
        for i, (delay, power_db) in enumerate(zip(delays, powers)):
            gain = 10**(power_db / 20) * np.exp(1j * 2 * np.pi * np.random.random())
            
            if delay == 0:
                output_signal += signal * gain
            else:
                # Create delayed version
                delayed_signal = np.zeros_like(signal, dtype=complex)
                delayed_signal[delay:] = signal[:-delay] * gain
                output_signal += delayed_signal
        
        # Normalize to maintain average power
        output_power = np.mean(np.abs(output_signal)**2)
        input_power = np.mean(np.abs(signal)**2)
        if output_power > 0:
            output_signal = output_signal * np.sqrt(input_power / output_power)
        
        return output_signal
    
    @staticmethod
    def simple_rayleigh_fading(signal, num_taps=3):
        """
        Simplified Rayleigh fading - more stable
        """
        N = len(signal)
        faded_signal = np.zeros(N, dtype=complex)
        
        for tap in range(num_taps):
            # Generate simple fading coefficients
            h_tap = (np.random.randn() + 1j * np.random.randn()) / np.sqrt(2)
            h_tap *= np.exp(-tap / 2)  # Exponential power delay profile
            
            if tap == 0:
                faded_signal += signal * h_tap
            else:
                # Simple delay
                delayed = np.roll(signal, tap)
                delayed[:tap] = 0
                faded_signal += delayed * h_tap
        
        # Normalize
        output_power = np.mean(np.abs(faded_signal)**2)
        input_power = np.mean(np.abs(signal)**2)
        if output_power > 0:
            faded_signal = faded_signal * np.sqrt(input_power / output_power)
        
        return faded_signal