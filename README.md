# 5G OFDM Baseband Transceiver Simulation

## 🚀 Project Overview
A comprehensive MATLAB/Python implementation of a 5G-like OFDM baseband transceiver system, designed to demonstrate physical layer concepts relevant to Qualcomm modem and systems engineering.

## 📋 Key Features
- **Complete OFDM Chain**: Bit generation → Modulation → IFFT → CP addition → Channel → FFT → Equalization → Demodulation
- **Multiple Modulation Schemes**: QPSK, 16QAM with constellation mapping
- **Advanced Channel Models**: AWGN, Multipath fading with realistic delay profiles
- **Channel Estimation**: Pilot-based LS and MMSE estimation with frequency interpolation
- **Equalization Techniques**: Zero Forcing (ZF) vs Minimum Mean Square Error (MMSE)
- **Comprehensive Analysis**: BER vs SNR performance under various conditions

## 🛠️ Technical Implementation

### System Parameters
- FFT Size: 64 points
- Cyclic Prefix: 16 samples (25% overhead)
- Active Subcarriers: 52
- Data Carriers: 39
- Pilot Carriers: 13
- SNR Range: 0-25 dB

### Key Algorithms
1. **OFDM Modulation/Demodulation**: IFFT/FFT with cyclic prefix handling
2. **Channel Estimation**: Linear interpolation from pilot subcarriers
3. **Equalization**: ZF and MMSE frequency-domain equalizers
4. **Performance Analysis**: BER calculation and visualization

## 📊 Performance Results
- MMSE equalization provides 2-3x BER improvement over ZF in multipath fading
- QPSK demonstrates superior robustness in challenging channel conditions
- Successful multipath compensation with proper channel estimation
- Near-theoretical performance achieved in AWGN channels

## 🎯 Qualcomm Relevance
This project directly aligns with Qualcomm's modem technologies:
- 5G NR physical layer processing
- Real-time channel estimation and equalization
- System performance validation methodologies
- Trade-off analysis between complexity and performance

## 🚀 Getting Started

### Prerequisites
```bash
pip install numpy matplotlib scipy

### **4. Run the Complete Analysis**

```bash
python project_report.py
python interview_prep.py