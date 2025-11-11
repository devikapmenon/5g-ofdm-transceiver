import numpy as np
import matplotlib.pyplot as plt

class Modulator:
    def __init__(self):
        self.modulation_schemes = {
            'BPSK': {'m': 2, 'constellation': np.array([-1, 1])},
            'QPSK': {'m': 4, 'constellation': np.array([-1-1j, -1+1j, 1-1j, 1+1j]) / np.sqrt(2)},
            '16QAM': {'m': 16, 'constellation': self.create_16qam_constellation()}
        }
    
    def create_16qam_constellation(self):
        # Create 16-QAM constellation (normalized to unit average power)
        real = np.array([-3, -1, 1, 3]) / np.sqrt(10)
        imag = np.array([-3, -1, 1, 3]) / np.sqrt(10)
        constellation = []
        for r in real:
            for i in imag:
                constellation.append(r + 1j*i)
        return np.array(constellation)
    
    def modulate(self, bits, modulation_type='QPSK'):
        """Convert bits to modulated symbols"""
        scheme = self.modulation_schemes[modulation_type]
        m = scheme['m']
        constellation = scheme['constellation']
        
        # Ensure number of bits is multiple of log2(m)
        bits_per_symbol = int(np.log2(m))
        if len(bits) % bits_per_symbol != 0:
            raise ValueError(f"Number of bits must be multiple of {bits_per_symbol}")
        
        # Convert bits to symbols
        symbols = []
        for i in range(0, len(bits), bits_per_symbol):
            bit_group = bits[i:i+bits_per_symbol]
            symbol_index = int(''.join(map(str, bit_group)), 2)
            symbols.append(constellation[symbol_index])
        
        return np.array(symbols)
    
    def demodulate(self, symbols, modulation_type='QPSK'):
        """Convert received symbols back to bits"""
        scheme = self.modulation_schemes[modulation_type]
        constellation = scheme['constellation']
        bits_per_symbol = int(np.log2(scheme['m']))
        
        bits = []
        for symbol in symbols:
            # Find closest constellation point
            distances = np.abs(symbol - constellation)
            symbol_index = np.argmin(distances)
            
            # Convert to bits
            symbol_bits = [int(b) for b in format(symbol_index, f'0{bits_per_symbol}b')]
            bits.extend(symbol_bits)
        
        return np.array(bits)
    
    def plot_constellation(self, symbols, modulation_type, title="Constellation Diagram"):
        """Plot constellation diagram"""
        plt.figure(figsize=(8, 6))
        plt.scatter(np.real(symbols), np.imag(symbols), alpha=0.6, label='Received')
        
        # Plot ideal constellation points
        ideal = self.modulation_schemes[modulation_type]['constellation']
        plt.scatter(np.real(ideal), np.imag(ideal), color='red', marker='x', s=100, label='Ideal')
        
        plt.grid(True)
        plt.axhline(y=0, color='k', linestyle='-', alpha=0.3)
        plt.axvline(x=0, color='k', linestyle='-', alpha=0.3)
        plt.xlabel('In-Phase')
        plt.ylabel('Quadrature')
        plt.title(title)
        plt.legend()
        plt.axis('equal')
        plt.show()