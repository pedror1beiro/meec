%% PERSE - Aula 2 - Exercício 3.3 / Exercise (4): Modulação e background subtraction
% Exemplo da vela (sinal fraco) com a luz do sol (fundo forte e lento).
% Um chopper modula apenas o SINAL, nunca o fundo:
%   y(t) = m(t)*s(t) + n(t),   m(t) = 1 (aberto) ou 0 (fechado)
% Com m = 1 mede-se sinal + ruído; com m = 0 mede-se só o ruído.
% Subtraindo as duas sequências fica só o sinal.
% Funciona porque o chopper é muito mais rápido que o fundo: entre uma
% amostra "aberta" e uma "fechada" o fundo quase não muda.

clear; close all; clc;

fs = 10000;                  % frequência de amostragem [Hz]
t  = 0:1/fs:4-1/fs;          % 4 s

% 1) Sinal de pequena amplitude (cintilação lenta da chama)
s = 0.10 + 0.05*sin(2*pi*1.3*t) + 0.03*sin(2*pi*2.7*t);

% 2) Ruído de grande amplitude e dinâmica lenta (fundo ~100x maior que o sinal)
n = 10 + 3*sin(2*pi*0.15*t) + 1.5*sin(2*pi*0.4*t);

% 3) Sinal de modulação: onda quadrada 0/1 a 1 kHz
fm = 1000;
m  = double(mod(t*fm, 1) < 0.5);

% Medição: só o sinal é modulado (+ um pouco de ruído branco do sensor)
y = m.*s + n + 0.01*randn(size(t));

% 4) Amostrar com a modulação: em cada período do chopper, média das
%    amostras com m = 1 (sinal + ruído) e com m = 0 (só ruído)
Np = fs/fm;                  % amostras por período do chopper
K  = floor(numel(t)/Np);     % número de períodos
Y  = reshape(y(1:K*Np), Np, K);
M  = reshape(m(1:K*Np), Np, K);
sinal_mais_ruido = sum(Y.*M) ./ sum(M);
so_ruido         = sum(Y.*(1-M)) ./ sum(1-M);

% 5) Recuperar o sinal: (sinal + ruído) - (ruído)
s_est = sinal_mais_ruido - so_ruido;
t_est = ((0:K-1) + 0.5) * Np/fs;   % instante central de cada período

erro = s_est - interp1(t, s, t_est);
fprintf('Fundo ~%.1f, sinal ~%.2f | erro RMS da recuperacao = %.4f\n', ...
        mean(n), mean(s), sqrt(mean(erro.^2)));

% Gráficos
figure;
subplot(4,1,1); plot(t, s, 'r'); grid on; title('1) Sinal pequeno s(t)');
subplot(4,1,2); plot(t, n, 'k'); grid on; title('2) Ruido de fundo grande e lento n(t)');
subplot(4,1,3); plot(t, m); grid on; xlim([1 1.01]); ylim([-0.2 1.2]);
title('3) Modulacao m(t) - chopper 1 kHz (zoom de 10 ms)');
subplot(4,1,4); plot(t, y); grid on; xlabel('t [s]');
title('Medicao y(t) = m(t)s(t) + n(t): o sinal nao se ve');

figure;
subplot(2,1,1);
plot(t_est, sinal_mais_ruido, 'r', t_est, so_ruido, 'b'); grid on;
legend('sinal + ruido (m = 1)', 'so ruido (m = 0)');
title('4) As duas sequencias amostradas');
subplot(2,1,2);
plot(t_est, s_est, 'b', t, s, 'r--', 'LineWidth', 1.2); grid on;
legend('recuperado', 's(t) real'); xlabel('t [s]');
title('5) Sinal recuperado = (sinal + ruido) - (so ruido)');
