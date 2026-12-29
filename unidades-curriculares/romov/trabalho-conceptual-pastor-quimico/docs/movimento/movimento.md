# Como o robô anda e sabe onde está

Contas em [`contas_movimento.py`](contas_movimento.py). **S** = suposição.

![Rodar, seguir a linha e localizar](movimento.png)

## 1. Cinemática: da velocidade do robô à das rodas

O robô não tem direção. Para virar, as rodas de um lado andam mais depressa do que as do outro, e todas são arrastadas um pouco de lado (figura a).

Para andar a *v* (m/s) e rodar a *ω* (rad/s), com raio da roda *r* = 0,20 m:

> ω_direita = (v + ω·B_ef/2) / r
> ω_esquerda = (v − ω·B_ef/2) / r

*B_ef* é a **via efetiva**. Sem derrapagem seria a distância entre as rodas, *B* = 0,68 m. Como as rodas são arrastadas, o robô roda menos do que elas "pedem", como se fosse mais largo:

> B_ef = B + E²/B = 0,68 + 0,70²/0,68 = **1,40 m**, ou seja, **2,1 vezes B**

*E* = 0,70 m é a distância entre eixos.

**De onde vem:** ao rodar no lugar, cada roda é arrastada de lado a ω·E/2. O atrito puxa ao contrário do deslizamento. Para o robô rodar a velocidade constante, o empurrão das rodas (braço B/2) tem de vencer esse arrasto (braço E/2). Isso só acontece se cada roda também patinar para a frente a ω·E²/(2B). Somando à velocidade sem derrapagem, ω·B/2, dá ω·B_ef/2.

**Limites:** supõe o peso igual nas quatro rodas, atrito igual em todas as direções e rotação no lugar. No terreno, o valor mede-se: manda-se o robô dar 10 voltas e compara-se com a IMU. Usar uma via mais larga do que a real para representar a derrapagem é o método habitual [1, 2].

| Movimento | Esquerda | Direita |
|---|---|---|
| Reta a 0,5 m/s | 24 rpm | 24 rpm |
| Canto por fora, com 4 m de raio | 20 rpm | 28 rpm |
| Rodar no lugar a 0,5 rad/s | −17 rpm | 17 rpm |
| 0,5 m/s e 0,5 rad/s ao mesmo tempo | 7 rpm | 41 rpm |

**Porque importa:** sem esta correção, o robô pedia 90° e rodava só 44°. Os motores têm de chegar às 41 rpm.

## 2. Seguir a linha

O robô anda numa linha paralela à cerca, 4 m para fora. Mede dois erros: a distância à linha (*e*) e o ângulo em relação a ela (*θ*). Depois roda para corrigir os dois:

> ω = −v·(κ²·e + 2κ·θ), com κ = 1 m⁻¹

O primeiro termo puxa-o para a linha. O segundo endireita-o antes de lá chegar, para não passar para o outro lado. O fator 2κ é o do **amortecimento crítico**: o regresso mais rápido sem oscilar.

**Resultado** (figura b): a partir de 1 m, fica a menos de 5 cm ao fim de 5 m. Funciona mesmo que a derrapagem real seja 1,5 ou 2,5 em vez de 2,1, porque o erro é medido e corrigido continuamente.

## 3. Saber onde está

| Sensor | O que dá | Problema |
|---|---|---|
| GNSS-RTK | Posição, com 2 cm (**S**) | Pode falhar debaixo das copas |
| Rodas (odometria) | Distância andada | Erra 3% da distância, por patinar (**S**) |
| IMU | Quanto rodou | Deriva devagar com o tempo |

Um **filtro de Kalman estendido (EKF)** junta-os. O estado é a posição e o rumo: (x, y, θ).

1. **Prever:** com as rodas e a IMU, calcula onde deve estar. A incerteza cresce.
2. **Corrigir:** quando chega o GNSS, puxa a estimativa para a medida. Puxa mais quanto mais confia nela. A incerteza desce.

"Estendido" quer dizer que as equações têm senos e cossenos, e o filtro as aproxima por retas em cada passo.

**Se perder o GNSS**, só há previsão, e o erro cresce com a distância (figura c). Conta de cabeça: 3% de 30 m = 0,9 m; o percentil 95 é cerca do dobro, 1,8 m.

A literatura diz que, debaixo de copas, o RTK pode dar poucos centímetros quando funciona, mas falha de forma intermitente [3], e que em pomares de montanha o erro pode ser de dezenas de centímetros [4]. Não encontrámos valores para olival.

## 4. A marca cai a 0,5 m? (R8)

Soma dos erros de posição, rumo e tiro, com 95% das marcas abaixo do valor:

| Situação | Erro da marca |
|---|---|
| Com GNSS | **0,34 m**, quase todo do tiro |
| 7 m sem GNSS | 0,5 m, o limite |
| 20 m sem GNSS | 1,2 m |
| 30 m sem GNSS | 1,8 m |
| 30 m sem GNSS, com os troncos vistos pelo LiDAR | 0,36 m |

- **O desvio do robô em relação à linha não conta para este erro.** A torre aponta a partir da posição estimada, por isso só conta o erro dessa estimativa.
- **Falta o rolar da bola.** Com GNSS, sobra margem para cerca de 0,15 m (desvio-padrão em cada direção). Numa encosta pode não chegar; tem de ser medido.
- **O erro sem GNSS é quase todo ao comprido da cerca.** A 20 m, o desvio para dentro ou para fora é só de 0,47 m.

### Solução: o robô fica na clareira e lança para debaixo da árvore

**Decidido, a partir de uma ideia do Francisco.** Quem tem de ficar debaixo da oliveira é a marca, não o robô. Os casos sem GNSS da tabela são o pior caso, para ele não ter de os viver.

1. Anda pelas clareiras, entre 2 e 5 m da cerca, por fora ou por dentro.
2. Lança dali para debaixo das árvores. O erro da marca depende da distância:

| Distância do tiro | Erro da marca, com GNSS | Altura máxima da bola |
|---|---|---|
| 2 m | 0,16 m | 1,2 m |
| 3 m | 0,25 m | 1,5 m |
| 4 m | 0,34 m | 1,7 m |
| 5 m | 0,44 m | 2,0 m |

3. Se tiver de passar debaixo de uma árvore, uma copa com cerca de 4 m de largura (**S**) fica abaixo do limite de 7 m.
4. Se andar mais de 7 m sem GNSS, deixa de lançar até o recuperar.

**O que pode falhar:** a bola bater nos ramos, por isso o robô só lança com o caminho livre, visto pela câmara e pelo LiDAR; o GNSS ser fraco também na clareira; as copas estarem pegadas. A simulação das cabras não inclui árvores, por isso não testa isto.

**Trabalho futuro:** usar os troncos vistos pelo LiDAR para se localizar em olivais fechados.

Suposições do tiro: a 4 m, 2,5% na velocidade e 1° na mira (desvios-padrão). Troncos: árvores de 7 em 7 m, mapa com 10 cm de erro, e cada tronco é sempre bem reconhecido, o que é otimista.

## Perguntas prováveis na defesa

- **Porque não usar o modelo do robô diferencial?** É o mesmo, mas com a via efetiva em vez da real. Sem isso, rodava metade do pedido.
- **E se a derrapagem mudar com o solo?** O controlo mede o erro e corrige. A posição não depende disso: o rumo vem da IMU, não das rodas.
- **Porque um filtro e não só GNSS?** O GNSS não dá o rumo diretamente, chega poucas vezes por segundo e falha debaixo das árvores.
- **E debaixo das oliveiras?** O robô não precisa de lá ir: fica na clareira, onde tem GNSS, e lança a marca. É uma das razões para lançar em vez de largar.
- **O que limita a precisão?** Com GNSS, o tiro. Sem GNSS, a odometria, e por isso ele para de lançar ao fim de 7 m.

## Fontes

Lidas só em resumo ou excerto; ler antes de citar.

1. Mandow et al. (2007), [Experimental kinematics for wheeled skid-steer mobile robots](https://doi.org/10.1109/IROS.2007.4399139), IROS
2. [Analysis and Experimental Kinematics of a Skid-Steering Wheeled Robot](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4481911/) (2015)
3. [ForVis](https://arxiv.org/pdf/2609.35482) (2026), voos debaixo de copas em floresta
4. Hiraoka et al. (2023), RTK-GNSS em pomares de montanha; falta confirmar a ligação
5. [Tree-SLAM](https://arxiv.org/html/2507.12093v1), localização com troncos e GPS: erro a partir de 18 cm
