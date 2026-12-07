function run_all()
%% PERSE - Aula 2 - corre todos os exercicios e guarda as figuras em ./figuras
scripts = {'ex1_random_walk', 'ex2_sinal_ruido', 'ex3_1_narrow_banding', ...
    'ex3_2_acumulacao', 'ex3_3_modulacao'};
if ~exist('figuras', 'dir'), mkdir('figuras'); end
for k = 1:numel(scripts)
    fprintf('\n===== %s =====\n', scripts{k});
    run_one(scripts{k});           % workspace proprio: o 'clear' dos scripts nao afeta este ciclo
    figs = flipud(findobj('Type', 'figure'));   % ordem de criacao
    for j = 1:numel(figs)
        ficheiro = fullfile('figuras', sprintf('%s_fig%d.png', scripts{k}, j));
        figure(figs(j)); drawnow;  % ativar a figura antes de gravar
        if exist('OCTAVE_VERSION', 'builtin')
            print(figs(j), ficheiro, '-dpng', '-r110');
        else
            exportgraphics(figs(j), ficheiro, 'Resolution', 150);
        end
    end
    close all;
end
end

function run_one(nome)
run(nome);
end