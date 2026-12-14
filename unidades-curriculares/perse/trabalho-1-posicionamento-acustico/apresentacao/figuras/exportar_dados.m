% Exporta os dados usados nas figuras dos slides para apresentacao/figuras/dados/.
% Correr a partir da pasta matlab/:  run('../apresentacao/figuras/exportar_dados.m')
set(0,'defaultfigurevisible','off');
aqui = fileparts(mfilename('fullpath'));
matlab_dir = fullfile(aqui, '..', '..', 'matlab');
old_pwd = cd(matlab_dir);
cleanup_pwd = onCleanup(@() cd(old_pwd));
O = fullfile(aqui, 'dados', filesep);
% perfis Argo
fs = {'argo_6901998_2025-07-20','argo_6901998_2025-07-30','argo_6901998_2025-08-09','argo_7901143_2025-07-14','argo_7901143_2025-07-24'};
for k = 1:numel(fs), [z,c] = carregar_argo(['dados/' fs{k} '.csv']); csvwrite([O 'c_' fs{k} '.csv'], [z c]); end
% enlace
r = linspace(100, 15000, 600)'; M = r;
for fk = [15 25 50], M = [M, 187 - (20*log10(r) + thorp(fk)*r/1000) - (ruido_ambiente(fk,3)+40) + 17]; end
csvwrite([O 'enlace.csv'], M);
% LBL
demo2_lbl; csvwrite([O 'lbl_track.csv'], [P est2D]); csvwrite([O 'lbl_hdop.csv'], hdop); csvwrite([O 'lbl_grid.csv'], [gx(1,:)' gy(:,1)]);
% comparacao
demo4_comparacao; csvwrite([O 'comp.csv'], [D' rmsL' rmsS rmsU]);
% filtro adaptado
p = [300 -150 -600]; [pest, Rm, x, y, n0, fsamp] = usbl_ping(p, 0); env = abs(y(:,1)); win = n0 + (-1500:2500);
csvwrite([O 'mf.csv'], [((win-1)/fsamp)' x(win,1) env(win)/max(env)]);
% kalman
demo6_kalman_lbl_dvl; csvwrite([O 'ekf.csv'], [P dr ekf lbl]);
% raio
[zv,cv] = carregar_argo('dados/argo_6901998_2025-07-20.csv'); [zA,cA] = carregar_argo('dados/argo_6901998_2025-07-30.csv');
[th, t, xr, zr] = tracar_raio(zv, cv, 980, 2000); R = c_media(zv,cv,0,980)*t;
csvwrite([O 'raio.csv'], [xr zr]); csvwrite([O 'raio_reta.csv'], [R*cos(th) R*sin(th) th t]);
xs = (100:100:3000)'; E = xs;
for zt = [500 1000 1900]
  er = zeros(size(xs)); eo = er;
  for j = 1:numel(xs), [th,t] = tracar_raio(zv,cv,zt,xs(j)); er(j) = c_media(zv,cv,0,zt)*t*cos(th)-xs(j); eo(j) = posicao_por_raio(zA,cA,th,t)-xs(j); end
  E = [E er eo];
end
csvwrite([O 'raio_erro.csv'], E);
% escada de erros: alvo (1500,1000), fundo 1000 m
base = struct('D',1000,'alvo',[1500 1000],'f',25,'SS',3,'SL',187,'B',10e3,'T',5e-3,'Llbl',1000,'Lsbl',30,'d_usbl',0.03,'hdg',0,'zv',zv,'cv',cv,'zc',zv,'cc',cv,'raio',true);
tt = @(X) sqrt(trace(X.C)+norm(X.b)^2);
S = {}; 
P1 = base; S{end+1} = P1;                                  % ideal: so aleatorio
P2 = base; P2.hdg = 0.1; S{end+1} = P2;                    % + heading 0.1
P3 = P2; P3.raio = false; S{end+1} = P3;                   % + ignora refracao
P4 = P3; P4.zc = [0 6000]; P4.cc = [1500 1500]; S{end+1} = P4;   % + nao mede o perfil
P5 = P4; P5.hdg = 1; S{end+1} = P5;                        % + instalacao nao calibrada
L = zeros(numel(S),4);
for k = 1:numel(S), Rr = modelo_posicionamento(S{k}); L(k,:) = [k tt(Rr.LBL) tt(Rr.SBL) tt(Rr.USBL)]; end
csvwrite([O 'escada.csv'], L); disp(L); disp(Rr.r_usbl)
