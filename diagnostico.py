def diagnosticar_frequencia(frequencias, amplitudes, f_rot):
    tolerancia = 1.5
    for f, amp in zip(frequencias, amplitudes):
        if abs(f - f_rot) <= tolerancia and amp > 0.1:
            return f"Falha detectada: possível desequilíbrio (pico em {f:.1f} Hz)"
    return "Nenhuma falha típica detectada (desequilíbrio não identificado)"
