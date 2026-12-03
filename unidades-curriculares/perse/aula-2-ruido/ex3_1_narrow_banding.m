%% PERSE - Aula 2 - Exercício 3.1: Narrow banding (redução da banda)
% O ruído branco tem potência em toda a banda [0, fs/2], mas o sinal só
% ocupa uma faixa estreita. Um filtro passa-banda à volta do sinal deixa-o
% passar e elimina a maior parte da potência do ruído.
% Ganho teórico de SNR ~ 10*log10((fs/2) / largura_de_banda).
%
% Os coeficientes também podem ser desenhados no filterDesigner do MATLAB
% (File > Export > Workspace) e usados no lugar do fir1/butter.

clear; close all; clc;
if exist('OCTAVE_VERSION', 'builtin'), pkg load signal; end   % só para Octave

fs = 1000;
t  = 0:1/fs:2-1/fs;
f0 = 50;                            % sinal de 50 Hz
s  = sin(2*pi*f0*t);
x  = s + 1.5*randn(size(t));        % sinal + ruído branco forte

banda = [45 55] / (fs/2);           % passa-banda 45-55 Hz (normalizado a Nyquist)

% Filtro FIR (ordem 200) e IIR Butterworth (ordem 4), para comparar.
% filter introduz atraso (no FIR: ordem/2 = 100 amostras = 0.1 s = 5 períodos
% de 50 Hz, por isso a saída continua em fase com o sinal original)
b_fir        = fir1(200, banda);
[b_iir, a_iir] = butter(4, banda);
y_fir = filter(b_fir, 1, x);
y_iir = filter(b_iir, a_iir, x);

% SNR antes e depois (ignora 0.2 s em cada ponta, onde o filtro tem transitórios)
m   = (t > 0.2) & (t < t(end) - 0.2);
SNR = @(est) 10*log10(sum(s(m).^2) / sum((est(m) - s(m)).^2));
fprintf('SNR entrada = %6.2f dB\n', SNR(x));
fprintf('SNR FIR     = %6.2f dB\n', SNR(y_fir));
fprintf('SNR IIR     = %6.2f dB\n', SNR(y_iir));

% Filtro desenhado no Filter Designer (FIR passa-banda: Fs = 1000 Hz,
% stopband 35/65 Hz, passband 45/55 Hz, 60 dB, ordem mínima = 198).
% Coeficientes exportados (Export > Coefficients) e guardados com:
%   save coef_filterDesigner.mat bandpassfir1_Num
if exist('coef_filterDesigner.mat', 'file')
    load('coef_filterDesigner.mat', 'bandpassfir1_Num');
    y_fd = filter(bandpassfir1_Num, 1, x);
    % atraso de (N-1)/2 amostras: alinhar com o sinal original antes de comparar
    d = (numel(bandpassfir1_Num) - 1) / 2;
    y_fd = [y_fd(d+1:end), zeros(1, d)];
    fprintf('SNR filterDesigner = %6.2f dB\n', SNR(y_fd));
end

% Sinais no tempo (zoom de 0.2 s)
figure;
subplot(3,1,1); plot(t, x, t, s, 'r'); grid on; xlim([0.5 0.7]);
title(sprintf('Entrada (SNR = %.1f dB)', SNR(x)));
subplot(3,1,2); plot(t, y_fir, t, s, 'r--'); grid on; xlim([0.5 0.7]);
title(sprintf('Depois do FIR (SNR = %.1f dB)', SNR(y_fir)));
subplot(3,1,3); plot(t, y_iir, t, s, 'r--'); grid on; xlim([0.5 0.7]);
title(sprintf('Depois do IIR (SNR = %.1f dB)', SNR(y_iir)));
xlabel('t [s]');

% Resposta em frequência dos dois filtros
[H_fir, f] = freqz(b_fir, 1, 2048, fs);
H_iir      = freqz(b_iir, a_iir, 2048, fs);
figure;
plot(f, 20*log10(abs(H_fir)), f, 20*log10(abs(H_iir))); grid on; ylim([-80 5]);
legend('FIR', 'IIR'); xlabel('f [Hz]'); ylabel('|H(f)| [dB]');
title('Resposta em frequencia dos filtros passa-banda');

