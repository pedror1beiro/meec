# PERSE — Exercícios da Aula 2 (Ruído) — Grupo 11

Exercícios da Aula 2 de Perceção e Sensores, feitos em MATLAB (também correm em Octave com o pacote `signal`).

| Exercício | Script | O que mostra |
|---|---|---|
| 1. Random walk | `ex1_random_walk.m` | Integração de ruído branco; desvio padrão a crescer com √k |
| 2. Sinal + ruído | `ex2_sinal_ruido.m` | Sinusoide de 10 Hz + ruído branco, no tempo e no espetro |
| 3.1 Narrow banding | `ex3_1_narrow_banding.m` | Filtros passa-banda 45–55 Hz (FIR `fir1`, IIR Butterworth e o FIR desenhado no Filter Designer) |
| 3.2 Acumulação | `ex3_2_acumulacao.m` | Média de n medições: S/N ∝ √n |
| 3.3 Modulação / background subtraction | `ex3_3_modulacao.m` | Chopper a 1 kHz modula só o sinal; (sinal + ruído) − (ruído) recupera o sinal |

## Como correr

```matlab
run_all
```

Corre os cinco scripts e guarda as figuras em `figuras/`.

## Filter Designer (3.1)

O enunciado pede o `filterDesigner` e o `signalAnalyzer`, que são ferramentas gráficas. O filtro foi desenhado no Filter Designer
(FIR passa-banda, Fs = 1000 Hz, stopband 35/65 Hz, passband 45/55 Hz, 60 dB, ordem mínima = 198) e os coeficientes
foram exportados para `coef_filterDesigner.mat`. O `ex3_1_narrow_banding.m` usa-os se o ficheiro existir.

As capturas do processo estão em `capturas-3.1/`:

1. `ex3_1_1_espetro_antes.png` — espetro do sinal com ruído no Signal Analyzer
2. `ex3_1_2_filterDesigner_passa_banda.png` — filtro no Filter Designer
3. `ex3_1_3_espetro_antes_vs_depois.png` — espetro antes e depois do filtro
4. `ex3_1_4_sinal_filtrado.png` — sinal filtrado (com anotações: atraso do FIR e ruído dentro da banda)
5. `ex3_1_5_SNR_resultados.png` — SNR de entrada e de cada filtro
