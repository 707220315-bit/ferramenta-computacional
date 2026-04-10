import numpy as np

def aplicar_fft(sinal, fs):
    N = len(sinal)
    T = 1.0 / fs
    yf = np.fft.fft(sinal)
    xf = np.fft.fftfreq(N, T)[:N//2]
    amplitudes = 2.0/N * np.abs(yf[0:N//2])
    return xf, amplitudes
