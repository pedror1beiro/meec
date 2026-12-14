function [p, H] = trilateracao(B, r, p0, z_fixo, W)
%TRILATERACAO Posicao por minimos quadrados nao lineares (Gauss-Newton).
%   Resolve  min_p  (r - rho)' * W * (r - rho)
%   B      : N x 3, posicoes conhecidas das referencias (transponders/hidrofones)
%   r      : N x 1, distancias medidas (slant ranges) [m]
%   p0     : 1 x 3, estimativa inicial
%   z_fixo : (opcional) profundidade conhecida pelo sensor de pressao.
%            Se for dado, so x e y sao estimados (problema 2D).
%   W      : (opcional) matriz de pesos N x N (por omissao identidade)
%   p      : 1 x 3, posicao estimada
%   H      : Jacobiano final (para calcular DOP)
if nargin < 4, z_fixo = []; end
if nargin < 5 || isempty(W), W = eye(numel(r)); end
p = p0(:)';
if ~isempty(z_fixo), p(3) = z_fixo; end
for it = 1:20
    d    = B - p;                         % vetores referencia - posicao
    rho  = max(sqrt(sum(d.^2, 2)), 1e-9); % distancias previstas
    res0 = (r(:) - rho)' * W * (r(:) - rho);
    J    = -d ./ rho;                     % derivada de rho em ordem a p
    if ~isempty(z_fixo), J = J(:,1:2); end
    dp   = (J' * W * J) \ (J' * W * (r(:) - rho)); % passo de Gauss-Newton
    alpha = 1;
    for ls = 1:10
        p_try = p;
        if isempty(z_fixo), p_try = p + alpha * dp'; else, p_try(1:2) = p(1:2) + alpha * dp'; end
        rho_try = max(sqrt(sum((B - p_try).^2, 2)), 1e-9);
        if (r(:) - rho_try)' * W * (r(:) - rho_try) <= res0 || alpha < 1e-3, break; end
        alpha = alpha / 2;
    end
    p = p_try;
    if norm(alpha * dp) < 1e-6, break; end
end
H = J;
end
