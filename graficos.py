import matplotlib.pyplot as plt

def plotar_sinal(tempo, sinal, salvar_em=None):
    plt.figure()
    plt.plot(tempo, sinal)
    plt.title("Sinal de Vibração")
    plt.xlabel("Tempo [s]")
    plt.ylabel("Aceleração")
    plt.grid(True)
    if salvar_em:
        plt.savefig(salvar_em)
    plt.close()

def plotar_fft(freqs, amps, salvar_em=None):
    plt.figure()
    plt.plot(freqs, amps)
    plt.title("Espectro de Frequência (FFT)")
    plt.xlabel("Frequência [Hz]")
    plt.ylabel("Amplitude")
    plt.grid(True)
    if salvar_em:
        plt.savefig(salvar_em)
    plt.close()
