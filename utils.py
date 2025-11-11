from tokenize import Special
import numpy as np
import matplotlib.pyplot as plt

def generate_random_bits(num_bits):
    """Generate random bits for transmission"""
    return np.random.randint(0, 2, num_bits)

def calculate_ber(original_bits, received_bits):
    """Calculate Bit Error Rate"""
    errors = np.sum(original_bits != received_bits)
    ber = errors / len(original_bits)
    return ber, errors

def calculate_evm(original_symbols, received_symbols):
    """Calculate Error Vector Magnitude"""
    error_vectors = received_symbols - original_symbols
    evm_rms = np.sqrt(np.mean(np.abs(error_vectors)**2))
    evm_db = 20 * np.log10(evm_rms / np.sqrt(np.mean(np.abs(original_symbols)**2)))
    return evm_rms, evm_db

def plot_ber_curves(snr_range, ber_results, theoretical_ber=None):
    """Plot BER vs SNR curves"""
    plt.figure(figsize=(10, 6))
    
    for label, ber_values in ber_results.items():
        plt.semilogy(snr_range, ber_values, 'o-', linewidth=2, label=label)
    
    if theoretical_ber is not None:
        plt.semilogy(snr_range, theoretical_ber, 'k--', linewidth=2, label='Theoretical AWGN')
    
    plt.xlabel('SNR (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title('BER vs SNR Performance')
    plt.grid(True, which='both')
    plt.legend()
    plt.ylim(1e-5, 1)
    plt.show()

def theoretical_ber_awgn(snr_db, modulation):
    """Theoretical BER for AWGN channel"""
    snr_linear = 10**(snr_db/10)
    
    if modulation == 'BPSK':
        return 0.5 * Special.erfc(np.sqrt(snr_linear))
    elif modulation == 'QPSK':
        return 0.5 * Special.erfc(np.sqrt(snr_linear))
    else:
        return None