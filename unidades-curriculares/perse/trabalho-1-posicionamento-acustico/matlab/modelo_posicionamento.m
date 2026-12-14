function R = modelo_posicionamento(P)
%MODELO_POSICIONAMENTO Erros de LBL, SBL e USBL para um cenario.
%   R = modelo_posicionamento(P) devolve, para cada sistema, o erro
%   aleatorio (covariancia 2x2, horizontal) e o erro sistematico (vies 2x1).
%   Campos de P (todos com valor por omissao em demo_interativa.m):
%     D         profundidade da agua [m]          alvo  posicao [x y] do alvo [m]
%     f         frequencia central [kHz]          SS    estado do mar (0-6)
%     SL        nivel de fonte [dB re 1uPa@1m]    B, T  banda [Hz] e duracao [s] do sinal
%     Llbl      lado da rede LBL [m]              Lsbl  baseline SBL [m]
%     d_usbl    abertura USBL [m]                 hdg   erro de heading [graus]
%     zv, cv    perfil real (verdade)             zc, cc  perfil usado pelo sistema
%     raio      USBL: true = corrige refracao (ray tracing com o perfil usado),
%               false = assume linha reta (opcional, por omissao true)
%
% Modelo:
%   aleatorio  : limite de Cramer-Rao do tempo de chegada (TWTT com ruido
%                independente na ida e na volta: sr = c*st/sqrt(2)) e da
%                diferenca de fase no USBL (su = lam/(2*pi*d)/sqrt(SNR_out))
%                com o SNR do enlace (Thorp + ruido de Urick/Knudsen)
%   sistematico: (1) velocidade do som usada vs perfil real (Argo)
%                (2) refracao no USBL: o raio verdadeiro e curvo (Snell no
%                    perfil real); o sistema usa linha reta ou ray tracing
%                    com o perfil que tem (assume c(0) local conhecido no
%                    transceiver; se c(0) tambem usasse c_usado, haveria
%                    um fator adicional c_usado/c(0) no angulo)
%                (3) erro de heading do navio (SBL e USBL)
%   Nao inclui: multipercurso, erro do GNSS, erros de calibracao, roll/pitch,
%   correlacao do percurso de ida no SBL ou correlacao entre pares no USBL.
%   No LBL e no SBL a refracao so muda a distancia em 2.a ordem (Fermat) e e ignorada.

zt = P.D - 20;                                   % alvo 20 m acima do fundo
pt = [P.alvo(:)' -zt];
lam = 1500 / (P.f*1e3);
NL = ruido_ambiente(P.f, P.SS) + 10*log10(P.B);
G  = 10*log10(P.B*P.T);
beta = P.B / sqrt(12);

    function [sr, snr] = sigma_r(r)              % desvio padrao da distancia (TWTT)
        TL  = 20*log10(max(r,1)) + thorp(P.f)*r/1000;
        snr = P.SL - TL - NL + G;                % SNR apos filtro adaptado [dB]
        st  = 1 / (pi*sqrt(8)*beta*sqrt(10^(snr/10)));
        sr  = 1500*st/sqrt(2);
    end
    function db = vies_r(r, z1, z2)              % vies de distancia por c errada
        cv = c_media(P.zv, P.cv, z1, z2);  cu = c_media(P.zc, P.cc, z1, z2);
        db = r*(cu/cv - 1);
    end

% ---------- LBL: rede quadrada no fundo, centrada na origem ----------
h = P.Llbl/2;
B = [-h -h -P.D; h -h -P.D; h h -P.D; -h h -P.D];
[R.LBL, R.snr_lbl] = trilat_erro(B, pt, @sigma_r, @vies_r, 0);

% ---------- SBL: triangulo de hidrofones no navio (origem) ----------
L = P.Lsbl;
H = [-L/2 -L/(2*sqrt(3)) 0; L/2 -L/(2*sqrt(3)) 0; 0 L/sqrt(3) 0];
[R.SBL, R.snr_sbl] = trilat_erro(H, pt, @sigma_r, @vies_r, P.hdg);

% ---------- USBL: transceiver na origem ----------
r = norm(pt);  u = pt / r;
[sr, snr] = sigma_r(r);  R.snr_usbl = snr;
su = lam/(2*pi*P.d_usbl) / sqrt(10^(snr/10));             % por eixo (cosseno diretor)
J  = [u(1) r 0; u(2) 0 r];                               % d(x,y)/d(r,ux,uy)
Cu = J * diag([sr^2 su^2 su^2]) * J';
if ~isfield(P, 'raio'), P.raio = true; end
xh_v = norm(pt(1:2));                              % distancia horizontal real
az   = atan2(pt(2), pt(1));
[th, tv] = tracar_raio(P.zv, P.cv, zt, xh_v);      % raio verdadeiro (curvo)
ray_ok = true;
if P.raio
    [xh, ~, ray_ok] = posicao_por_raio(P.zc, P.cc, th, tv);  % ray tracing com o perfil usado
else
    xh = c_media(P.zc, P.cc, 0, zt) * tv * cos(th);   % linha reta no angulo medido
end
bias = (xh - xh_v) * [cos(az); sin(az)];
a = P.hdg*pi/180;  Rz = [cos(a) -sin(a); sin(a) cos(a)];
bias = bias + (Rz*pt(1:2)' - pt(1:2)');
R.USBL = struct('C', Cu, 'b', bias, 'r', r);
R.r_usbl = r;
R.ray_ok = ray_ok;

R.NL = NL;  R.G = G;
end

function [S, snr_min] = trilat_erro(Bref, pt, fsig, fvies, hdg)
% Erro aleatorio (linearizado) e vies sistematico (trilateracao 2D nao linear).
N = size(Bref,1);  J = zeros(N,2);  sr = zeros(N,1);  db = zeros(N,1);  snr = zeros(N,1);  r_true = zeros(N,1);
for i = 1:N
    d = pt - Bref(i,:);  r = norm(d);
    r_true(i) = r;
    J(i,:) = d(1:2) / r;
    [sr(i), snr(i)] = fsig(r);
    db(i) = fvies(r, -Bref(i,3), -pt(3));
end
W  = diag(1 ./ sr.^2);
C  = inv(J' * W * J);
pe = trilateracao(Bref, r_true + db, pt, pt(3), W);
b  = (pe(1:2) - pt(1:2))';
if hdg ~= 0                                   % referencia no navio: roda com o heading
    a = hdg*pi/180;  Rz = [cos(a) -sin(a); sin(a) cos(a)];
    b = b + (Rz*pt(1:2)' - pt(1:2)');
end
S = struct('C', C, 'b', b, 'r', 0);
snr_min = min(snr);
end
