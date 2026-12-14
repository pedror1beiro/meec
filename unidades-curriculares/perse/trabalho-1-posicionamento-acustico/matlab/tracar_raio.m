function [th0, t, xr, zr, ok] = tracar_raio(z, c, zt, xt)
%TRACAR_RAIO Raio acustico entre a superficie e um alvo, num meio em camadas.
%   [th0, t, xr, zr, ok] = tracar_raio(z, c, zt, xt)
%   z, c : perfil de velocidade do som (profundidade [m], c [m/s])
%   zt   : profundidade do alvo [m] (> 0);   xt : distancia horizontal [m]
%   th0  : angulo do raio na superficie, medido a horizontal [rad] -- e o
%          angulo de chegada que o USBL mede (reciprocidade)
%   t    : tempo de propagacao num sentido [s]
%   xr,zr: trajetoria do raio (para graficos);  ok: false se nao ha raio direto
%
%   Lei de Snell em camadas: cos(theta)/c = p constante ao longo do raio.
%   Em cada camada de espessura dz:  dx = dz/tan(theta),  dt = dz/(c sin(theta)).
%   O angulo de lancamento que acerta no alvo encontra-se por bisseccao.
dz = 1;
zz = (0:dz:zt)';
if zz(end) < zt, zz = [zz; zt]; end
dzv = diff(zz);
cc = interp1(z, c, min(zz, z(end)), 'linear', 'extrap');
cm = (cc(1:end-1) + cc(2:end)) / 2;            % c no meio de cada camada

if xt <= 0
    th0 = pi/2;  t = sum(dzv ./ cm);  ok = true;
    if nargout > 2, xr = zeros(size(zz)); zr = zz; end
    return;
end

    function [x, tt] = percurso(th)
        p = cos(th) / cc(1);
        cs = p * cm;                            % cos(theta) em cada camada
        if any(cs >= 1), x = Inf; tt = Inf; return; end   % o raio volta para cima
        sn = sqrt(1 - cs.^2);
        x  = sum(dzv .* cs ./ sn);
        tt = sum(dzv ./ (cm .* sn));
    end

lo = 1e-4;  hi = pi/2 - 1e-9;  ok = true;
if percurso(hi) > xt, ok = false; end           % alvo inatingivel
for k = 1:60                                    % x diminui quando o raio fica mais vertical
    m = (lo + hi) / 2;
    if percurso(m) > xt, lo = m; else, hi = m; end
end
th0 = (lo + hi) / 2;
[x, t] = percurso(th0);
if ~isfinite(x), ok = false; end
if nargout > 2                                  % trajetoria completa
    p  = cos(th0) / cc(1);
    cs = p * cm;  sn = sqrt(max(1 - cs.^2, 1e-12));
    xr = [0; cumsum(dzv .* cs ./ sn)];
    zr = zz;
end
end
