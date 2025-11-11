import numpy as np
import matplotlib.pyplot as plt

from modulation import Modulator

class OFDMTransceiver:
    def __init__(self, FFT_size=64, CP_length=16, subcarriers=52, pilot_spacing=4):
        """
        Initialize OFDM Transceiver
        """
        self.FFT_size = FFT_size
        self.CP_length = CP_length
        self.subcarriers = subcarriers
        self.pilot_spacing = pilot_spacing
        
        # Calculate number of data and pilot carriers
        self.pilot_carriers = self._create_pilot_carriers()
        self.data_carriers = self._create_data_carriers()
        
        self.modulator = Modulator()
        
        print(f"OFDM System: {FFT_size} FFT, {CP_length} CP, {subcarriers} subcarriers")
        print(f"Data carriers: {len(self.data_carriers)}, Pilot carriers: {len(self.pilot_carriers)}")
    
    def _create_pilot_carriers(self):
        """Create pilot carrier indices - use symmetric placement"""
        # Use fixed pilot positions for better interpolation
        start_idx = 2  # Skip DC and edge carriers
        end_idx = self.subcarriers - 2
        pilot_indices = list(range(start_idx, end_idx, self.pilot_spacing))
        return pilot_indices
    
    def _create_data_carriers(self):
        """Create data carrier indices (excluding pilots and DC)"""
        all_carriers = set(range(self.subcarriers))
        pilot_set = set(self.pilot_carriers)
        data_carriers = list(all_carriers - pilot_set)
        return sorted(data_carriers)
    
    def generate_pilot_symbols(self, modulation='QPSK'):
        """Generate known pilot symbols with unit power"""
        num_pilots = len(self.pilot_carriers)
        # Use fixed QPSK symbols for pilots: [1+1j, 1-1j, -1+1j, -1-1j]/sqrt(2)
        pilot_options = np.array([1+1j, 1-1j, -1+1j, -1-1j]) / np.sqrt(2)
        pilot_symbols = np.tile(pilot_options, int(np.ceil(num_pilots/4)))[:num_pilots]
        return pilot_symbols
    
    def ofdm_modulate(self, data_symbols, modulation='QPSK'):
        """
        OFDM Modulation: Map symbols to subcarriers and perform IFFT
        """
        # Generate pilot symbols
        pilot_symbols = self.generate_pilot_symbols(modulation)
        
        # Create frequency domain representation
        ofdm_freq = np.zeros(self.FFT_size, dtype=complex)
        
        # Map data symbols to data carriers (only use available subcarriers)
        available_data_carriers = self.data_carriers[:len(data_symbols)]
        ofdm_freq[available_data_carriers] = data_symbols[:len(available_data_carriers)]
        
        # Map pilot symbols to pilot carriers
        ofdm_freq[self.pilot_carriers] = pilot_symbols
        
        # Perform IFFT to get time domain signal
        ofdm_time = np.fft.ifft(ofdm_freq) * np.sqrt(self.FFT_size)
        
        # Add cyclic prefix
        cp = ofdm_time[-self.CP_length:]
        ofdm_symbol_with_cp = np.concatenate([cp, ofdm_time])
        
        return ofdm_symbol_with_cp
    
    def ofdm_demodulate(self, received_signal, channel_estimation=True):
        """
        OFDM Demodulation: Remove CP and perform FFT
        """
        # Remove cyclic prefix
        symbol_without_cp = received_signal[self.CP_length:self.CP_length + self.FFT_size]
        
        # Perform FFT
        received_freq = np.fft.fft(symbol_without_cp) / np.sqrt(self.FFT_size)
        
        # Extract data and pilot symbols
        received_pilots = received_freq[self.pilot_carriers]
        received_data = received_freq[self.data_carriers]
        
        channel_response = None
        if channel_estimation:
            # Perform channel estimation using pilots
            channel_response = self.estimate_channel_simple(received_pilots)
        
        return received_data, channel_response, received_pilots
    
    def estimate_channel_simple(self, received_pilots):
        """
        Simple but robust channel estimation
        """
        # Known transmitted pilots
        transmitted_pilots = self.generate_pilot_symbols()
        
        # Least Squares estimation at pilot positions
        H_pilots = received_pilots / transmitted_pilots
        
        # Simple interpolation - use nearest neighbor for robustness
        channel_est = np.zeros(self.FFT_size, dtype=complex)
        
        for i in range(self.FFT_size):
            # Find closest pilot
            distances = np.abs(np.array(self.pilot_carriers) - i)
            closest_idx = np.argmin(distances)
            channel_est[i] = H_pilots[closest_idx]
        
        return channel_est
    
    def estimate_channel_linear(self, received_pilots):
        """
        Linear interpolation channel estimation
        """
        transmitted_pilots = self.generate_pilot_symbols()
        H_pilots = received_pilots / transmitted_pilots
        
        # Linear interpolation
        pilot_positions = np.array(self.pilot_carriers)
        all_positions = np.arange(self.FFT_size)
        
        # Handle interpolation at boundaries
        H_real = np.interp(all_positions, pilot_positions, np.real(H_pilots))
        H_imag = np.interp(all_positions, pilot_positions, np.imag(H_pilots))
        
        return H_real + 1j * H_imag