%% PERSE - Aula 2 - Exercício 2: Sinal contaminado com ruído
% Sinal sinusoidal + ruído branco gaussiano. No domínio do tempo o sinal
% quase desaparece, mas no espetro continua a ser um pico bem definido,
% enquanto o ruído branco se espalha por todas as frequências.

clear; close all; clc;

fs = 1000;              % frequência de amostragem [Hz]
t  = 0:1/fs:1-1/fs;     % 1 s de sinal
N  = numel(t);

% Sinal (10 Hz) e ruído branco
f0 = 10;
s  = sin(2*pi*f0*t);
x  = s + 0.8*randn(1, N);

% Relação sinal/ruído em dB (potência do sinal / potência do ruído)
SNR = 10*log10(sum(s.^2) / sum((x - s).^2));
fprintf('SNR = %.2f dB\n', SNR);

% Domínio do tempo
figure;
subplot(2,1,1);
plot(t, x); hold on; plot(t, s, 'r', 'LineWidth', 1.5); grid on;
legend('sinal + ruido', 'sinal');
title(sprintf('Sinal de %d Hz + ruido branco (SNR = %.1f dB)', f0, SNR));
xlabel('t [s]');

% Espetro de amplitude (só frequências positivas)
f = (0:N/2-1) * fs/N;
X = abs(fft(x)) / N;
subplot(2,1,2);
plot(f, X(1:N/2)); grid on;
title('Espetro: pico em 10 Hz, ruido espalhado por todas as frequencias');
xlabel('f [Hz]'); ylabel('|X(f)|');
