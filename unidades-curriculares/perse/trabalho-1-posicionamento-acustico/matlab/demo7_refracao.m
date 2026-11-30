%% DEMO 7 - Refracao: o som nao anda em linha reta (perfil Argo real)
% Trabalho PERSE - Posicionamento acustico subaquatico
% Num meio estratificado o raio obedece a lei de Snell, cos(theta)/c(z) = cte,
% e curva para a zona de menor velocidade. O USBL mede o ANGULO DE CHEGADA
% e o TEMPO: se assumir linha reta, coloca o alvo no sitio errado.
% Perfil verdadeiro: boia Argo 6901998, 20/07/2025, 38.67N 12.55W.
close all; clc;

[zv, cv] = carregar_argo('dados/argo_6901998_2025-07-20.csv');      % verdade
[zA, cA] = carregar_argo('dados/argo_6901998_2025-07-30.csv');      % perfil "de outro dia"

% ---------- 1) um raio: verdadeiro vs linha reta ----------
zt = 980;  xt = 2000;
[th, t, xr, zr] = tracar_raio(zv, cv, zt, xt);
R  = c_media(zv, cv, 0, zt) * t;                 % distancia que o USBL calcula
xa = R*cos(th);  za = R*sin(th);                 % posicao assumindo linha reta
fprintf('Alvo a %d m de profundidade e %d m na horizontal\n', zt, xt);
fprintf('  angulo em linha reta: %.2f graus | angulo de chegada real: %.2f graus\n', atan2d(zt, xt), rad2deg(th));
fprintf('  linha reta -> erro horizontal %+.1f m, vertical %+.1f m\n', xa - xt, za - zt);
fprintf('  (a distancia quase nao muda: %.2f m vs %.2f m em linha reta)\n', R, hypot(xt, zt));

% ---------- 2) erro vs distancia horizontal ----------
xs = 100:100:3000;  zs = [500 1000 1900];
e_reta = zeros(numel(zs), numel(xs));  e_outro = e_reta;  e_1500 = e_reta;
for i = 1:numel(zs)
    for j = 1:numel(xs)
        [th, t] = tracar_raio(zv, cv, zs(i), xs(j));
        Rv = c_media(zv, cv, 0, zs(i)) * t;
        e_reta(i,j)  = Rv*cos(th) - xs(j);                         % perfil certo, linha reta
        e_1500(i,j)  = 1500*t*cos(th) - xs(j);                     % 1500 m/s, linha reta
        xh = posicao_por_raio(zA, cA, th, t);
        e_outro(i,j) = xh - xs(j);                                 % ray tracing c/ perfil de outro dia
    end
end
for i = 1:numel(zs)
    fprintf('Alvo a %4d m: erro a 1000/3000 m -> linha reta %+5.1f/%+5.1f m | ray tracing (perfil 10 dias depois) %+5.2f/%+5.2f m\n', ...
        zs(i), e_reta(i, xs==1000), e_reta(i, end), e_outro(i, xs==1000), e_outro(i, end));
end

figure('Name', 'Demo7 - Refracao');
subplot(1,3,1);
plot(cv, zv, 'k', 'LineWidth', 1.8); hold on; plot(cA, zA, 'r--', 'LineWidth', 1.2);
set(gca, 'YDir', 'reverse'); ylim([0 2000]); grid on;
xlabel('c [m/s]'); ylabel('profundidade [m]'); legend('20/07 (verdade)', '30/07', 'Location', 'southwest');
title('Perfis Argo reais');

subplot(1,3,2);
[th, t, xr, zr] = tracar_raio(zv, cv, 980, 2000);
R = c_media(zv, cv, 0, 980) * t;
plot(xr, zr, 'b', 'LineWidth', 2); hold on;
plot([0 R*cos(th)], [0 R*sin(th)], 'r--', 'LineWidth', 1.5);
plot(2000, 980, 'kx', 'MarkerSize', 12, 'LineWidth', 2); plot(R*cos(th), R*sin(th), 'ro', 'MarkerFaceColor', 'r');
set(gca, 'YDir', 'reverse'); grid on; axis([0 2300 0 1100]);
xlabel('distancia horizontal [m]'); ylabel('profundidade [m]');
legend('raio real (curvo)', 'linha reta no angulo medido', 'alvo real', 'posicao assumida', 'Location', 'southwest');
title('O raio curva: o angulo medido engana');

subplot(1,3,3); hold on; grid on;
cor = lines(numel(zs));
for i = 1:numel(zs)
    plot(xs, abs(e_reta(i,:)), '-', 'Color', cor(i,:), 'LineWidth', 2);
    plot(xs, abs(e_outro(i,:)), ':', 'Color', cor(i,:), 'LineWidth', 2);
end
set(gca, 'YScale', 'log'); ylim([0.01 200]);
xlabel('distancia horizontal [m]'); ylabel('erro horizontal [m]');
legend('500 m reta', '500 m ray tracing', '1000 m reta', '1000 m ray tracing', '1900 m reta', '1900 m ray tracing', 'Location', 'southeast');
title({'Linha reta vs ray tracing', '(ray tracing com perfil de 10 dias depois)'});
