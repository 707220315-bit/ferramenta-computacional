import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from scipy.stats import skew, kurtosis
from io import StringIO
import base64
from PIL import Image
from io import BytesIO

st.markdown("""
<style>
/* Esconder header inteiro */
header {visibility: hidden;}

/* Esconder toolbar (menu + perfil) */
div[data-testid="stToolbar"] {display: none !important;}

/* Esconder botão deploy */
button[kind="header"] {display: none !important;}

/* Esconder rodapé */
footer {visibility: hidden;}

/* Remove espaço vazio do topo */
.block-container {
    padding-top: 0rem !important;
}
</style>
""", unsafe_allow_html=True)

# Função para codificar a imagem .jpg para base64
def set_background(jpg_file):
    with open(jpg_file, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode()
    
    # Define como imagem de fundo no estilo do app
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# Chamada da função com o nome do seu arquivo
set_background("fundo2.jpg")

# Função para converter imagem em base64
def get_base64_of_image(img_path):
    with open(img_path, "rb") as img_file:
        img_bytes = img_file.read()
    return base64.b64encode(img_bytes).decode()

# Caminho do logo
logo_path = "logo.png"
logo_base64 = get_base64_of_image(logo_path)

# HTML para centralizar imagem + texto
st.markdown(f"""
<div style='text-align: center; padding: 20px;'>
    <img src='data:image/png;base64,{logo_base64}' width='200'/>
    <h2 style='color: white;'>Universidade Católica de Moçambique</h2>
    <h4 style='color: white;'>Faculdade de Engenharia</h4>
    <h4 style='color: white;'>Departamento de Engenharia Mecânica</h4>
    <h3 style='color: white;'>BEM-VINDO AO RIRO DIAGNÓSTICO DE FALHAS</h3>
    <p style='color: white;'><strong>Desenvolvido por:</strong> Inarcio Vicente Ribeiro | 2026</p>
</div>
""", unsafe_allow_html=True)

def diagnosticar_falha(freq, fft_vals, f_rot):
    falha = "Desconhecida"
    msg = ""

    # Picos principais
    pico_1x = fft_vals[np.argmin(np.abs(freq - f_rot))]
    pico_2x = fft_vals[np.argmin(np.abs(freq - 2*f_rot))]
    pico_3x = fft_vals[np.argmin(np.abs(freq - 3*f_rot))]

    pico_1x_nivel = pico_1x / np.max(fft_vals)
    pico_2x_nivel = pico_2x / np.max(fft_vals)
    pico_3x_nivel = pico_3x / np.max(fft_vals)

    # Lógica de diagnóstico simples
    if pico_1x_nivel > 0.7 and pico_2x_nivel < 0.3:
        falha = "Falha na Detonação"
        msg = "Pico dominante em 1x frequência de rotação."
    elif pico_1x_nivel > 0.4 and pico_2x_nivel > 0.4:
        falha = "Falha De Ignição"
        msg = "Presença de picos em 1x, 2x e até 3x f_rot."
    elif np.count_nonzero(fft_vals > 0.6 * np.max(fft_vals)) > 20:
        falha = "Folga mecânica"
        msg = "Múltiplos picos de alta frequência com ruído elevado."
    elif np.any((freq > 100) & (freq < 300) & (fft_vals > 0.5 * np.max(fft_vals))):
        falha = "Falha no Pistão"
        msg = "Picos significativos entre 100–300 Hz, típico de falhas no Pistão."
    elif np.any((freq > 500) & (fft_vals > 0.6 * np.max(fft_vals))):
        falha = "Falhas em Rolamento"
        msg = "Pico de alta magnitude acima de 500 Hz indica possível ressonância estrutural."
    else:
        msg = "Assinatura de falha não detectada com clareza."

    return falha, msg, pico_1x, pico_2x, pico_3x

def plot_time_series(data):
    st.subheader("Sinal no Domínio do Tempo")
    fig, ax = plt.subplots()
    ax.plot(data['Tempo'], data['Aceleracao'])
    ax.set_xlabel("Tempo (s)")
    ax.set_ylabel("Aceleração (m/s²)")
    ax.grid(True)
    st.pyplot(fig)

def plot_frequency_spectrum(data, f_rot):
    st.subheader("Espectro de Frequência (FFT)")
    y = data['Aceleracao'].values
    t = data['Tempo'].values
    n = len(y)
    T = t[1] - t[0]
    freq = np.fft.rfftfreq(n, T)
    fft_vals = np.abs(np.fft.rfft(y))

    falha, msg, p1, p2, p3 = diagnosticar_falha(freq, fft_vals, f_rot)

    fig, ax = plt.subplots()
    ax.plot(freq, fft_vals)
    ax.set_xlabel("Frequência (Hz)")
    ax.set_ylabel("Magnitude")
    ax.grid(True)
    st.pyplot(fig)

    st.subheader("Diagnóstico Automático")
    st.success(f"Falha detectada: **{falha}**")
    st.info(msg)

    rms = np.sqrt(np.mean(y**2))
    skewness = skew(y)
    kurt = kurtosis(y)

    st.subheader("Indicadores Estatísticos")
    st.write(f"- RMS: {rms:.4f}")
    st.write(f"- Skewness: {skewness:.4f}")
    st.write(f"- Kurtosis: {kurt:.4f}")

    # Exportar relatório
    report = pd.DataFrame({
        'Diagnóstico': [falha],
        'Mensagem': [msg],
        'Pico_1x': [p1],
        'Pico_2x': [p2],
        'Pico_3x': [p3],
        'RMS': [rms],
        'Skewness': [skewness],
        'Kurtosis': [kurt]
    })

    st.subheader("Exportar Relatório")
    csv = report.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="relatorio_diagnostico.csv">Baixar relatório CSV</a>'
    st.markdown(href, unsafe_allow_html=True)

st.title("Diagnóstico de Falhas em Motores OTTO")

uploaded_file = st.file_uploader("Faça upload de um arquivo CSV com colunas 'Tempo' e 'Aceleracao'")
f_rot = st.number_input("Frequência de rotação (Hz)", value=30)

if uploaded_file is not None:
    try:
        data = pd.read_csv(uploaded_file)
        if 'Tempo' in data.columns and 'Aceleracao' in data.columns:
            st.success("Arquivo carregado com sucesso.")
            plot_time_series(data)
            plot_frequency_spectrum(data, f_rot)
        else:
            st.error("O arquivo deve conter as colunas 'Tempo' e 'Aceleracao'.")
    except Exception as e:
        st.error(f"Erro ao ler o arquivo: {e}")

# Rodapé institucional
st.markdown("""
<style>
.rodape {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    background-color: #f0f2f6;
    color: #333;
    text-align: center;
    padding: 10px;
    font-size: 14px;
}
</style>
<div class="rodape">
    Universidade Católica de Moçambique | Engenharia Mecânica | Inarcio Ribeiro © 2026
</div>
""", unsafe_allow_html=True)
