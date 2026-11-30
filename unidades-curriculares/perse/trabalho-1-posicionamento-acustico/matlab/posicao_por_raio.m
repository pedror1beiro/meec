function [xh, zh] = posicao_por_raio(z, c, th0, t)
%POSICAO_POR_RAIO Inverte o tracado: dado o angulo de chegada th0 [rad, a
%   horizontal] e o tempo num sentido t [s], percorre o raio no perfil (z, c)
%   ate esgotar o tempo. Devolve a distancia horizontal xh e a profundidade zh.
%   E o que um USBL faz quando "corrige a refracao" com o perfil que mediu.
dz = 1;
zmax = min(6000, 1600 * t + 10);                  % o raio nunca desce mais do que c*t
zz = (0:dz:zmax)';
cc = interp1(z, c, min(zz, z(end)), 'linear', 'extrap');
cm = (cc(1:end-1) + cc(2:end)) / 2;
p  = cos(th0) / cc(1);
cs = p * cm;
n  = find(cs >= 1, 1);                            % ponto de viragem (se existir)
if ~isempty(n), cs = cs(1:n-1); cm = cm(1:n-1); end
sn = sqrt(1 - cs.^2);
dt = dz ./ (cm .* sn);   dx = dz * cs ./ sn;
T  = [0; cumsum(dt)];    X  = [0; cumsum(dx)];    Z = (0:numel(dt))' * dz;
k  = find(T >= t, 1);
if isempty(k)                                     % tempo maior que o percurso calculado
    xh = X(end); zh = Z(end); return;
end
f  = (t - T(k-1)) / (T(k) - T(k-1));              % interpolacao dentro da camada
xh = X(k-1) + f * (X(k) - X(k-1));
zh = Z(k-1) + f * (Z(k) - Z(k-1));
end
