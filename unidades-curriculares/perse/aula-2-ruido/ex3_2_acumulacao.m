%% PERSE - Aula 2 - Exercício 3.2: Acumulação do sinal
% Repete-se a mesma medição n vezes e faz-se a média:
%  - o sinal é igual em todas as medições, por isso mantém-se;
%  - o ruído é independente, a sua variância soma-se e o desvio padrão
%    da média cai com 1/sqrt(n).
% Resultado: S/N (amplitude) ~ sqrt(n), i.e. +10*log10(n) dB em potência.

clear; close all; clc;

fs = 1000;
t  = 0:1/fs:0.5-1/fs;
s  = sin(2*pi*5*t) .* exp(-3*t);    % sinal que se repete em cada medição
sigma = 2;                           % ruído muito maior que o sinal

% n_max medições: cada linha = sinal + uma realização diferente de ruído
n_max   = 1024;
medidas = repmat(s, n_max, 1) + sigma*randn(n_max, numel(t));

% SNR da média para n = 1, 2, 4, ..., 1024
n_lista = 2.^(0:10);
SNR = zeros(size(n_lista));
for i = 1:numel(n_lista)
    media  = mean(medidas(1:n_lista(i), :), 1);
    SNR(i) = 10*log10(sum(s.^2) / sum((media - s).^2));
end
SNR_teorico = SNR(1) + 10*log10(n_lista);

% Média com poucas e com muitas medições
figure;
ns = [1 16 256 1024];
for i = 1:4
    subplot(2,2,i);
    plot(t, mean(medidas(1:ns(i), :), 1), t, s, 'r', 'LineWidth', 1.2); grid on;
    title(sprintf('media de %d medidas', ns(i))); xlabel('t [s]');
end

% SNR simulado vs teórico
figure;
semilogx(n_lista, SNR, 'o-', n_lista, SNR_teorico, 'r--'); grid on;
legend('simulado', 'teorico (S/N ~ \surd{n})', 'Location', 'northwest');
xlabel('n (medidas acumuladas)'); ylabel('SNR [dB]');
title('Cada x4 medidas o S/N duplica (+6 dB)');
