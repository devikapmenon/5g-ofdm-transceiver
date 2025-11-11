import numpy as np
import matplotlib.pyplot as plt
from ofdm_transceiver import OFDMTransceiver
from channel_models import ChannelModels
from equalizers import Equalizers
from modulation import Modulator
from utils import generate_random_bits, calculate_ber

def simple_test():
    """Simple test to debug the system"""
    print("🔧 Simple OFDM System Test")
    print("=" * 40)
    
    # Simple parameters
    ofdm = OFDMTransceiver(FFT_size=64, CP_length=16)
    modulator = Modulator()
    channel = ChannelModels()
    
    # Generate test data
    bits_per_symbol = len(ofdm.data_carriers) * 2
    original_bits = generate_random_bits(bits_per_symbol)
    print(f"Generated {len(original_bits)} bits")
    
    # Modulate
    data_symbols = modulator.modulate(original_bits, 'QPSK')
    print(f"Modulated to {len(data_symbols)} QPSK symbols")
    
    # OFDM modulation
    tx_signal = ofdm.ofdm_modulate(data_symbols)
    print(f"OFDM symbol length: {len(tx_signal)}")
    
    # Simple AWGN channel
    rx_signal = channel.awgn_channel(tx_signal, snr_db=20)
    print("Applied AWGN channel")
    
    # OFDM demodulation
    rx_symbols, channel_est, rx_pilots = ofdm.ofdm_demodulate(rx_signal, channel_estimation=True)
    print(f"Demodulated {len(rx_symbols)} symbols")
    print(f"Channel estimate shape: {channel_est.shape if channel_est is not None else 'None'}")
    
    # Simple equalization (just scale if no channel est)
    if channel_est is not None:
        equalizer = Equalizers()
        equalized_symbols = equalizer.apply_equalization(
            rx_symbols, channel_est[ofdm.data_carriers], 'ZF', 20
        )
    else:
        equalized_symbols = rx_symbols  # No equalization
    
    # Demodulate
    received_bits = modulator.demodulate(equalized_symbols, 'QPSK')
    print(f"Demodulated to {len(received_bits)} bits")
    
    # Calculate BER
    ber, errors = calculate_ber(original_bits, received_bits)
    print(f"BER: {ber:.6f} ({errors} errors)")
    
    # Plot simple results
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 3, 1)
    plt.scatter(np.real(data_symbols), np.imag(data_symbols), alpha=0.6, label='Original')
    plt.scatter(np.real(equalized_symbols), np.imag(equalized_symbols), alpha=0.6, label='Received')
    plt.title('Constellation')
    plt.grid(True)
    plt.legend()
    
    plt.subplot(1, 3, 2)
    if channel_est is not None:
        plt.plot(np.abs(channel_est))
        plt.title('Channel Estimate')
        plt.grid(True)
    
    plt.subplot(1, 3, 3)
    plt.stem(original_bits[:20], linefmt='b-', markerfmt='bo', label='Original')
    plt.stem(received_bits[:20], linefmt='r--', markerfmt='rx', label='Received')
    plt.title('First 20 Bits')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()

def quick_ber_simulation():
    """Quick BER simulation without complex processing"""
    print("\n📊 Quick BER Simulation")
    print("=" * 40)
    
    ofdm = OFDMTransceiver(FFT_size=64, CP_length=16)
    modulator = Modulator()
    channel = ChannelModels()
    equalizer = Equalizers()
    
    snr_range = [0, 5, 10, 15, 20]
    ber_results = []
    
    bits_per_symbol = len(ofdm.data_carriers) * 2
    
    for snr_db in snr_range:
        print(f"SNR = {snr_db} dB...", end=' ')
        errors = 0
        total_bits = 0
        
        for _ in range(10):  # Fewer iterations for speed
            original_bits = generate_random_bits(bits_per_symbol)
            data_symbols = modulator.modulate(original_bits, 'QPSK')
            
            # Transmit and receive
            tx_signal = ofdm.ofdm_modulate(data_symbols)
            
            # Apply channel - use simpler multipath for now
            rx_signal = channel.multipath_channel(tx_signal)
            rx_signal = channel.awgn_channel(rx_signal, snr_db)
            
            # Demodulate with simple processing
            rx_symbols, channel_est, _ = ofdm.ofdm_demodulate(rx_signal, channel_estimation=True)
            
            if channel_est is not None:
                equalized_symbols = equalizer.apply_equalization(
                    rx_symbols, channel_est[ofdm.data_carriers], 'ZF', snr_db
                )
            else:
                equalized_symbols = rx_symbols
            
            received_bits = modulator.demodulate(equalized_symbols, 'QPSK')
            
            errors += np.sum(original_bits != received_bits)
            total_bits += len(original_bits)
        
        ber = errors / total_bits if total_bits > 0 else 0
        ber_results.append(ber)
        print(f"BER = {ber:.4f}")
    
    # Plot results
    plt.figure(figsize=(8, 6))
    plt.semilogy(snr_range, ber_results, 'bo-', linewidth=2)
    plt.xlabel('SNR (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title('Quick BER Simulation')
    plt.grid(True, which='both')
    plt.show()

if __name__ == "__main__":
    simple_test()
    quick_ber_simulation()