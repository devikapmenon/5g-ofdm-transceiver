import numpy as np
import matplotlib.pyplot as plt
from ofdm_transceiver import OFDMTransceiver
from channel_models import ChannelModels
from equalizers import Equalizers
from modulation import Modulator
from utils import *
def main():
    print("🚀 5G OFDM Baseband Transceiver Simulation")
    print("=" * 50)
    
    # Simulation parameters
    FFT_SIZE = 64
    CP_LENGTH = 16
    NUM_SYMBOLS = 20  # Increased for better statistics
    MODULATION = 'QPSK'
    SNR_RANGE = np.arange(0, 21, 2)
    
    # Initialize components
    ofdm = OFDMTransceiver(FFT_size=FFT_SIZE, CP_length=CP_LENGTH)
    channel = ChannelModels()
    modulator = Modulator()
    equalizer = Equalizers()
    
    # Calculate bits per OFDM symbol
    bits_per_symbol = len(ofdm.data_carriers) * 2  # QPSK: 2 bits per symbol
    
    # Store results
    ber_results = {
        'AWGN': [],
        'Rayleigh Fading (no EQ)': [],
        'Rayleigh Fading (ZF EQ)': [],
        'Rayleigh Fading (MMSE EQ)': []
    }
    
    print(f"Simulation Parameters:")
    print(f"  FFT Size: {FFT_SIZE}")
    print(f"  CP Length: {CP_LENGTH}") 
    print(f"  Data Carriers: {len(ofdm.data_carriers)}")
    print(f"  Pilot Carriers: {len(ofdm.pilot_carriers)}")
    print(f"  Bits per OFDM symbol: {bits_per_symbol}")
    print(f"  Modulation: {MODULATION}")
    print(f"  SNR Range: {SNR_RANGE} dB")
    print(f"  OFDM Symbols per SNR: {NUM_SYMBOLS}")
    print()
    
    for snr_db in SNR_RANGE:
        print(f"Running simulation for SNR = {snr_db:2d} dB...", end=' ')
        
        total_errors = {'AWGN': 0, 'Rayleigh Fading (no EQ)': 0, 'Rayleigh Fading (ZF EQ)': 0, 'Rayleigh Fading (MMSE EQ)': 0}
        total_bits = 0
        
        for symbol_idx in range(NUM_SYMBOLS):
            # Generate exactly the right number of bits
            original_bits = generate_random_bits(bits_per_symbol)
            
            # Modulate bits to symbols
            data_symbols = modulator.modulate(original_bits, MODULATION)
            
            # OFDM Modulation
            ofdm_symbol = ofdm.ofdm_modulate(data_symbols, MODULATION)
            
            # === AWGN Channel ===
            received_awgn = channel.awgn_channel(ofdm_symbol, snr_db)
            demod_data_awgn, _, _ = ofdm.ofdm_demodulate(received_awgn, channel_estimation=False)
            received_bits_awgn = modulator.demodulate(demod_data_awgn, MODULATION)
            total_errors['AWGN'] += np.sum(original_bits != received_bits_awgn)
            
            # === Rayleigh Fading Channel ===
            # Apply fading + AWGN
            received_fading, channel_taps = channel.rayleigh_fading_channel(ofdm_symbol, doppler_freq=100)
            received_fading = channel.awgn_channel(received_fading, snr_db)
            
            # Without equalization
            demod_data_fading, _, _ = ofdm.ofdm_demodulate(received_fading, channel_estimation=False)
            received_bits_fading = modulator.demodulate(demod_data_fading, MODULATION)
            total_errors['Rayleigh Fading (no EQ)'] += np.sum(original_bits != received_bits_fading)
            
            # With ZF equalization
            demod_data_fading_eq, channel_est, _ = ofdm.ofdm_demodulate(received_fading, channel_estimation=True)
            equalized_data_zf = equalizer.apply_equalization(
                demod_data_fading_eq, 
                channel_est[ofdm.data_carriers], 
                method='ZF', 
                snr_db=snr_db
            )
            received_bits_zf = modulator.demodulate(equalized_data_zf, MODULATION)
            total_errors['Rayleigh Fading (ZF EQ)'] += np.sum(original_bits != received_bits_zf)
            
            # With MMSE equalization
            equalized_data_mmse = equalizer.apply_equalization(
                demod_data_fading_eq, 
                channel_est[ofdm.data_carriers], 
                method='MMSE', 
                snr_db=snr_db
            )
            received_bits_mmse = modulator.demodulate(equalized_data_mmse, MODULATION)
            total_errors['Rayleigh Fading (MMSE EQ)'] += np.sum(original_bits != received_bits_mmse)
            
            total_bits += len(original_bits)
        
        # Calculate BER for this SNR
        for key in ber_results.keys():
            ber = total_errors[key] / total_bits
            ber_results[key].append(ber)
        
        print(f"BER: AWGN={ber_results['AWGN'][-1]:.4f}, "
              f"Fading(no EQ)={ber_results['Rayleigh Fading (no EQ)'][-1]:.4f}, "
              f"ZF={ber_results['Rayleigh Fading (ZF EQ)'][-1]:.4f}, "
              f"MMSE={ber_results['Rayleigh Fading (MMSE EQ)'][-1]:.4f}")
    
    # Plot comprehensive results
    plt.figure(figsize=(15, 10))
    
    # Plot 1: BER vs SNR
    plt.subplot(2, 2, 1)
    markers = ['o', 's', '^', 'd']
    colors = ['blue', 'red', 'green', 'purple']
    
    for (key, ber_values), marker, color in zip(ber_results.items(), markers, colors):
        plt.semilogy(SNR_RANGE, ber_values, marker=marker, color=color, linewidth=2, label=key)
    
    plt.xlabel('SNR (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title('BER vs SNR - Different Channel Conditions and Equalizers')
    plt.grid(True, which='both', alpha=0.3)
    plt.legend()
    plt.ylim(1e-4, 1)
    
    # Plot 2: Performance improvement with equalization
    plt.subplot(2, 2, 2)
    no_eq_ber = np.array(ber_results['Rayleigh Fading (no EQ)'])
    zf_improvement = no_eq_ber / (np.array(ber_results['Rayleigh Fading (ZF EQ)']) + 1e-10)
    mmse_improvement = no_eq_ber / (np.array(ber_results['Rayleigh Fading (MMSE EQ)']) + 1e-10)
    
    plt.plot(SNR_RANGE, zf_improvement, 'g^-', linewidth=2, label='ZF Improvement')
    plt.plot(SNR_RANGE, mmse_improvement, 'md-', linewidth=2, label='MMSE Improvement')
    plt.xlabel('SNR (dB)')
    plt.ylabel('BER Improvement Factor')
    plt.title('Equalization Performance Improvement')
    plt.grid(True)
    plt.legend()
    
    # Plot 3: BER at high SNR (zoomed)
    plt.subplot(2, 2, 3)
    high_snr_mask = SNR_RANGE >= 10
    for (key, ber_values), marker, color in zip(ber_results.items(), markers, colors):
        plt.semilogy(SNR_RANGE[high_snr_mask], np.array(ber_values)[high_snr_mask], 
                    marker=marker, color=color, linewidth=2, label=key)
    
    plt.xlabel('SNR (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title('BER vs SNR (High SNR Region)')
    plt.grid(True, which='both', alpha=0.3)
    plt.legend()
    
    # Plot 4: Summary table
    plt.subplot(2, 2, 4)
    plt.axis('off')
    
    # Create summary table
    summary_data = []
    for i, snr in enumerate(SNR_RANGE):
        if i % 3 == 0:  # Show every 3rd SNR to avoid clutter
            summary_data.append([
                f"{snr} dB",
                f"{ber_results['AWGN'][i]:.4f}",
                f"{ber_results['Rayleigh Fading (no EQ)'][i]:.4f}",
                f"{ber_results['Rayleigh Fading (ZF EQ)'][i]:.4f}",
                f"{ber_results['Rayleigh Fading (MMSE EQ)'][i]:.4f}"
            ])
    
    table = plt.table(cellText=summary_data,
                     colLabels=['SNR', 'AWGN', 'Fading (no EQ)', 'Fading (ZF)', 'Fading (MMSE)'],
                     loc='center',
                     cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.5)
    plt.title('BER Summary Table')
    
    plt.tight_layout()
    plt.show()
    
    print("\n✅ Simulation completed successfully!")
    print("📊 Comprehensive results have been plotted")
    
    return ber_results

def demo_single_transmission():
    """Demo a single transmission to show the complete chain"""
    print("\n" + "="*50)
    print("Single Transmission Demo")
    print("="*50)
    
    # Initialize system
    ofdm = OFDMTransceiver(FFT_size=64, CP_length=16)
    modulator = Modulator()
    channel = ChannelModels()
    
    # Generate exactly the right number of bits for one OFDM symbol
    bits_per_symbol = len(ofdm.data_carriers) * 2  # QPSK: 2 bits per symbol
    original_bits = generate_random_bits(bits_per_symbol)
    print(f"Original bits ({len(original_bits)} bits, first 20): {original_bits[:20]}")
    
    # Modulate
    data_symbols = modulator.modulate(original_bits, 'QPSK')
    print(f"Generated {len(data_symbols)} QPSK symbols for {len(ofdm.data_carriers)} data carriers")
    
    # OFDM modulation
    tx_signal = ofdm.ofdm_modulate(data_symbols)
    print(f"Transmitted OFDM symbol length: {len(tx_signal)} samples (CP: {ofdm.CP_length}, FFT: {ofdm.FFT_size})")
    
    # Channel effects - combine fading and AWGN
    rx_signal, channel_taps = channel.rayleigh_fading_channel(tx_signal, doppler_freq=10)
    rx_signal = channel.awgn_channel(rx_signal, snr_db=20)
    print(f"Applied Rayleigh fading + AWGN (20 dB SNR)")
    
    # OFDM demodulation with channel estimation
    rx_symbols, channel_est, rx_pilots = ofdm.ofdm_demodulate(rx_signal, channel_estimation=True)
    print(f"Demodulated {len(rx_symbols)} data symbols, estimated channel response")
    
    # Equalization
    equalizer = Equalizers()
    equalized_symbols = equalizer.apply_equalization(
        rx_symbols, 
        channel_est[ofdm.data_carriers], 
        'MMSE',  # Use MMSE for better performance
        snr_db=20
    )
    print("Applied MMSE equalization")
    
    # Demodulate
    received_bits = modulator.demodulate(equalized_symbols, 'QPSK')
    
    # Calculate performance
    ber, errors = calculate_ber(original_bits, received_bits)
    evm_rms, evm_db = calculate_evm(data_symbols, equalized_symbols)
    
    print(f"\n📊 Performance Results:")
    print(f"  Bit Error Rate: {ber:.6f} ({errors} errors out of {len(original_bits)} bits)")
    print(f"  EVM: {evm_rms:.4f} ({evm_db:.2f} dB)")
    print(f"  Received bits (first 20): {received_bits[:20]}")
    
    # Plot comprehensive results
    plt.figure(figsize=(16, 12))
    
    # Plot 1: Constellation before and after equalization
    plt.subplot(2, 3, 1)
    plt.scatter(np.real(rx_symbols), np.imag(rx_symbols), alpha=0.6, label='Before Equalization')
    plt.scatter(np.real(equalized_symbols), np.imag(equalized_symbols), alpha=0.6, label='After Equalization')
    ideal = modulator.modulation_schemes['QPSK']['constellation']
    plt.scatter(np.real(ideal), np.imag(ideal), color='red', marker='x', s=100, label='Ideal QPSK')
    plt.grid(True)
    plt.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    plt.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    plt.xlabel('In-Phase')
    plt.ylabel('Quadrature')
    plt.title('Constellation: Before vs After Equalization')
    plt.legend()
    plt.axis('equal')
    
    # Plot 2: Channel frequency response
    plt.subplot(2, 3, 2)
    plt.plot(np.arange(len(channel_est)), np.abs(channel_est))
    plt.xlabel('Subcarrier Index')
    plt.ylabel('|H(f)|')
    plt.title('Estimated Channel Frequency Response')
    plt.grid(True)
    
    # Plot 3: Bit comparison
    plt.subplot(2, 3, 3)
    comparison_length = min(30, len(original_bits))
    plt.stem(range(comparison_length), original_bits[:comparison_length], 
             linefmt='b-', markerfmt='bo', basefmt=' ', label='Original')
    plt.stem(range(comparison_length), received_bits[:comparison_length], 
             linefmt='r--', markerfmt='rx', basefmt=' ', label='Received')
    plt.title(f'Bit Comparison (First {comparison_length} bits)')
    plt.xlabel('Bit Index')
    plt.ylabel('Bit Value')
    plt.legend()
    plt.grid(True)
    
    # Plot 4: OFDM spectrum
    plt.subplot(2, 3, 4)
    fft_result = np.fft.fftshift(np.fft.fft(tx_signal[ofdm.CP_length:]))  # Remove CP for spectrum
    freq = np.fft.fftshift(np.fft.fftfreq(len(fft_result)))
    plt.plot(freq, 20*np.log10(np.abs(fft_result) + 1e-10))
    plt.xlabel('Normalized Frequency')
    plt.ylabel('Power Spectral Density (dB)')
    plt.title('OFDM Signal Spectrum')
    plt.grid(True)
    
    # Plot 5: Time domain signal
    plt.subplot(2, 3, 5)
    plt.plot(np.real(tx_signal[:100]), label='Real')
    plt.plot(np.imag(tx_signal[:100]), label='Imag')
    plt.xlabel('Sample Index')
    plt.ylabel('Amplitude')
    plt.title('Time Domain Signal (First 100 samples)')
    plt.legend()
    plt.grid(True)
    
    # Plot 6: Error pattern
    plt.subplot(2, 3, 6)
    errors = original_bits != received_bits
    error_indices = np.where(errors)[0]
    if len(error_indices) > 0:
        plt.stem(error_indices, np.ones(len(error_indices)), linefmt='r-', markerfmt='ro')
        plt.title(f'Error Positions ({len(error_indices)} errors)')
    else:
        plt.text(0.5, 0.5, 'No Errors!', ha='center', va='center', transform=plt.gca().transAxes, fontsize=14)
        plt.title('Error Positions (No errors)')
    plt.xlabel('Bit Index')
    plt.ylabel('Error')
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()
    
    return ber, evm_db

if __name__ == "__main__":
    main()
    demo_single_transmission()