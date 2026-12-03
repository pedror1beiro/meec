%% PERSE - Aula 2 - Exercício 1: Random walk
% Um random walk é a integração (soma acumulada) de ruído branco:
%   x[k] = x[k-1] + w[k]
% Como as variâncias se somam, var(x[k]) = k*sigma^2, ou seja, o
% desvio padrão cresce com sqrt(k): o random walk "afasta-se" de zero.

clear; close all; clc;

N     = 1000;   % amostras por sequência
M     = 5;      % número de sequências
sigma = 1;      % desvio padrão do ruído branco
k     = 1:N;

% Ruído branco gaussiano (cada coluna é uma sequência) e respetiva integração
w = sigma * randn(N, M);
x = cumsum(w);

% Gráficos: ruído branco em cima, random walk em baixo (com a envolvente ±2σ√k)
figure;
subplot(2,1,1);
plot(k, w); grid on;
title('Ruido branco'); xlabel('k'); ylabel('w[k]');

subplot(2,1,2);
plot(k, x); hold on; grid on;
plot(k, 2*sigma*sqrt(k), 'k--', k, -2*sigma*sqrt(k), 'k--');
title('Random walk (integracao do ruido branco) e envolvente \pm2\sigma\surd{k}');
xlabel('k'); ylabel('x[k]');
