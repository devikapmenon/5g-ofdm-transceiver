import numpy as np

class Equalizers:
    @staticmethod
    def zero_forcing_equalization(received_symbols, channel_response):
        """
        Zero Forcing Equalization
        
        Parameters:
        received_symbols: Symbols after FFT
        channel_response: Estimated channel frequency response
        
        Returns:
        equalized_symbols: Symbols after ZF equalization
        """
        # Avoid division by zero
        channel_response = np.where(np.abs(channel_response) < 1e-10, 
                                  1e-10, channel_response)
        
        equalized_symbols = received_symbols / channel_response
        return equalized_symbols
    
    @staticmethod
    def mmse_equalization(received_symbols, channel_response, snr_db):
        """
        Minimum Mean Square Error Equalization
        
        Parameters:
        received_symbols: Symbols after FFT
        channel_response: Estimated channel frequency response
        snr_db: Signal-to-Noise Ratio in dB
        
        Returns:
        equalized_symbols: Symbols after MMSE equalization
        """
        snr_linear = 10**(snr_db / 10)
        
        # MMSE equalizer weights
        H_conj = np.conj(channel_response)
        H_power = np.abs(channel_response)**2
        
        equalizer_weights = H_conj / (H_power + 1/snr_linear)
        
        equalized_symbols = received_symbols * equalizer_weights
        return equalized_symbols
    
    @staticmethod
    def apply_equalization(received_symbols, channel_response, method='ZF', snr_db=20):
        """
        Apply selected equalization method
        
        Parameters:
        received_symbols: Received data symbols
        channel_response: Channel frequency response
        method: Equalization method ('ZF' or 'MMSE')
        snr_db: SNR for MMSE equalization
        
        Returns:
        equalized_symbols: Equalized symbols
        """
        if method == 'ZF':
            return Equalizers.zero_forcing_equalization(received_symbols, channel_response)
        elif method == 'MMSE':
            return Equalizers.mmse_equalization(received_symbols, channel_response, snr_db)
        else:
            raise ValueError("Unknown equalization method. Use 'ZF' or 'MMSE'")