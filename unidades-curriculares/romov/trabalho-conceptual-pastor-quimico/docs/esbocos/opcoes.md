# Três opções para o robô

Versão de 29 de dezembro de 2026. **O Francisco escolheu a opção 2 com partes da 1; falta o Pedro confirmar.** O resultado é a [versão 1](#versão-1-lançador-com-carapaça). As contas saem de [`contas_opcoes.py`](contas_opcoes.py): mudar lá um valor e voltar a correr.

## Requisitos provisórios

**S** = suposição nossa. **F** = tem fonte em [`cheiros.md`](../cheiros.md). **C** = calculado a partir dos outros valores.

| N.º | Requisito | Justificação | Como verificar |
|---|---|---|---|
| R1 | Fechar a cerca de 8 ha (1131 m) com marcas a 4 m ou menos | Duas marcas com 2 m de alcance tocam-se a 4 m (**S**: alcance; **C**: perímetro de um quadrado) | Simulação: maior falha na cerca |
| R2 | Renovar em 5 h ou menos as marcas que têm cabras por perto | Mais de 5 h de efeito num comedouro (**F**), não numa cerca; longe das cabras, renovar só gasta cheiro | Simulação: tentativas em marcas com mais de 5 h |
| R3 | Levar cheiro para um dia de 8 h: 3 kg | O pior de 120 dias simulados gasta 2,6 kg (**C**; **S**: 5 g por marca e modelo das cabras) | Simulação: cheiro gasto no pior dia |
| R4 | Usar dois cheiros, com menos de 1% de mistura | Alternar pode atrasar a habituação (**S**: benefício e 1%) | Análise do percurso de cada cheiro; num protótipo, grânulos de duas cores |
| R5 | Subir 15° a 0,5 m/s e não tombar de lado até 30° | Encosta de olival, com o dobro como margem (**S**) | Contas de potência e de centro de massa |
| R6 | Passar obstáculos de 0,06 m, com 0,20 m livres por baixo; contornar os maiores | Era 0,10 m; baixado a 29 dez, porque a conta dá cerca de 0,065 m (**C**, com atrito 0,6 **S**) | Desenho e conta de binário ao subir um degrau |
| R7 | Trabalhar 8 h e acabar com 20% de bateria | Um dia de pastoreio (**S**) | Balanço de energia |
| R8 | Pôr a marca a 0,5 m ou menos do ponto escolhido | É 1/8 do espaço entre marcas (**S**) | Soma dos erros de posição e de colocação |
| R9 | Detetar cabras a 20 m; parar ao contacto; não tombar com uma cabra de 50 kg em cima, numa encosta de 15° | A 1 m/s, 20 m dão 20 s para reagir (**S**) | Campo de visão no desenho; conta de tombamento com cabra |
| R10 | Deixar pelo menos metade da área sem cheiro, com água e comida | O cheiro funciona por medo; os 50% são **S** | Conta da área à volta da linha |

Os mais frágeis são R1 (não há dados de alcance) e R5 (falta escolher o terreno).

### A versão 1 cumpre?

| N.º | Resultado | Cumpre? |
|---|---|---|
| R1 | 283 marcas a 4 m; a cerca base fica pronta em cerca de 40 min | Sim, depois da primeira volta |
| R2 | Cerca de 19% das tentativas encontram uma marca com mais de 5 h | **Em parte:** o robô não vê todas as cabras |
| R3 | Leva 3 kg | Sim |
| R4 | Um depósito, um tubo e um cano por cheiro | Sim, no desenho |
| R5 | 196 W a subir 15°; tomba a 41° | Sim |
| R6 | Sobe cerca de 0,065 m; 0,22 m livres | Sim, à justa |
| R7 | Gasta 793 de 960 Wh úteis | Sim, com 17% de folga |
| R8 | Com GNSS: 0,34 m em 95% das marcas, sem contar com o rolar da bola. Sem GNSS: deixa de lançar ao fim de 7 m ([contas](../movimento/movimento.md)) | Sim, lançando das clareiras e depois de [acertar o tiro](../lancador/lancador.md); falta escolher como corrigir quando a bola não se vê, e medir quanto rola e o efeito das rajadas |
| R9 | Câmara até cerca de 40 m; para-choques; tomba a 27° com cabra em cima | Sim, no papel |
| R10 | O cheiro ocupa cerca de 3% do campo com 2 m de alcance, e 14% com 10 m | Sim |

Conta do R10: a faixa de dentro mede 283² - (283 - 2d)², a dividir por 80 000 m², em que d é o alcance.

## As três opções

### 1. Tartaruga que carimba ([desenho](opcao-1.svg))

1,05 × 0,75 × 0,70 m. Corpo baixo, tudo debaixo de uma carapaça.

- **Ideia forte:** a roda de trás é o doseador. Um pino empurra o cheiro para o chão a cada 1, 2 ou 3 voltas da roda (1,26, 2,51 ou 3,77 m). Marca sem parar.
- **Ponto fraco:** o pneu fica com cheiro e pode sujar zonas que deviam ficar livres. A lama pode tapar o carimbo. As câmaras estão a 0,4 m do chão, por isso o mato tapa-lhes a vista.
- **Por confirmar:** se 35° de inclinação chegam para uma cabra escorregar. Com atrito de 0,6 chegam (31°), mas as cabras trepam bem.

### 2. Lançador ([desenho](opcao-2.svg))

1,20 × 0,80 × 1,25 m. Corpo elevado, torre giratória, mastro e quatro rodas que viram.

- **Ideia forte:** põe a marca até 6 m de distância, a andar, por cima de pedras e muros baixos. O robô calcula o tiro e corrige-o com a câmara.
- **Ponto fraco:** ramos no caminho, bolas que rolam na encosta e erro que cresce com a distância. Com 5% de erro na velocidade, falha 0,35 m a 4 m e 0,54 m a 6 m. Cumpre R8 até cerca de 5 m, sem contar com o rolar.
- **Segurança:** 0,13 J por bola a 6 m. Mesmo assim, não lança com uma cabra ou pessoa perto do alvo ou da trajetória.

### 3. Põe e recolhe ([desenho](opcao-3.svg))

1,30 × 0,75 × 0,95 m. Dois módulos ligados por uma articulação: cápsulas à frente, bateria atrás.

- **Ideia forte:** é a única que retira o cheiro. Menos exposição sem necessidade pode significar menos habituação, que é a pergunta do trabalho.
- **Ponto fraco:** 60 cápsulas só cobrem 236 m, não os 1131 m. Mudar uma frente de 200 m para outro lado demora cerca de 45 min, e as cabras são mais rápidas. Podem também roer ou arrastar as cápsulas. O elevador fica exposto a pancadas.
- **Atenção:** os grânulos ficam dentro de uma cápsula, em vez de soltos. É uma variante da decisão tomada; se não a quiserem, esta opção cai.

## Contas rápidas

| | 1. Tartaruga | 2. Lançador | 3. Põe e recolhe |
|---|---|---|---|
| Massa | 55 kg | 68 kg | 67 kg |
| Altura do centro de massa | 0,30 m | 0,43 m | 0,34 m |
| Ângulo de tombar de lado | 46° | 39° | 43° |
| O mesmo, com cabra de 50 kg em cima | 24° | 27° | 25° |
| Potência no plano / a subir 15° | 45 / 160 W | 55 / 197 W | 55 / 195 W |
| Binário por roda a subir 15° | 9,6 Nm | 11,8 Nm | 11,7 Nm |
| Bateria (80% utilizável) | 600 Wh | 800 Wh | 700 Wh |
| Gasto em 8 h, com 2 voltas | 401 de 480 Wh | 580 de 640 Wh | 499 de 560 Wh |
| Autonomia sempre a andar | 4,6 h | 4,6 h | 4,3 h |

Fórmulas: ângulo = arctan(meia via / altura do centro de massa); potência = m·g·(sen θ + 0,1·cos θ)·v / 0,6. Atrito de rolamento 0,1, rendimento 60% e bateria de 120 Wh/kg são suposições. O gasto conta metade do percurso a subir 5°, sem recuperar energia nas descidas.

**O que as contas mostram:** cerca de 80% da energia vai para sensores e computador (40 a 60 W, suposição), não para andar. Poupar aí rende mais do que aliviar o robô.

**Limites:** o tombamento é calculado parado, com o centro de massa ao meio. A opção 3 pode tombar mais cedo quando está dobrada ou torcida; a conta do degrau também ignora a articulação. O binário da tabela é só para a subida, sem degraus.

## Cumprem os requisitos?

Avaliação feita com os requisitos iniciais (R2: todas as marcas; R3: 2,8 kg).

| | 1 | 2 | 3 |
|---|---|---|---|
| R1 cerca completa | Sim | Sim | **Não**, só 236 m |
| R2 renovar em 5 h | Sim, 38 min por volta | Sim, 38 min por volta | Só na frente ativa |
| R3 cheiro para 8 h | No limite: 300 marcas por volta, 3,0 kg | Sim, 3 kg | **Não** para a cerca toda (0,9 kg) |
| R4 não misturar | Sim | Sim | Sim, a melhor |
| R5 encosta | Sim | Sim | Sim, com a reserva acima |
| R6 obstáculos de 0,06 m | Sim, à justa (0,062 m) | Sim, à justa (0,061 m) | Sim (cerca de 0,07 m) |
| R7 8 h | Sim | Sim | Sim, sem contar o elevador |
| R8 precisão | Provável, depende do GNSS | Até cerca de 5 m | Provável, depende do GNSS |
| R9 cabras | Vista fraca; melhor no contacto | Melhor vista; torre exposta | Boa vista; elevador exposto |
| R10 zona livre | Risco: pneus com cheiro | Depende da decisão | Melhor, retira o cheiro |

## Comparação

Notas de 1 a 5; são opinião, para discutir. Na dificuldade, 5 é o mais fácil.

| | 1. Tartaruga | 2. Lançador | 3. Põe e recolhe |
|---|---|---|---|
| Originalidade | 4 | 4 | 5 |
| Facilidade | 4 | 3 | 2 |
| Robustez | 4 | 3 | 2 |
| Conteúdo de robótica | 2 | 5 | 5 |
| Responde à pergunta do trabalho | 3 | 4 | 4 |
| **Total** | **17** | **19** | **18** |
| Como vira | Como um tanque | Quatro rodas direcionais | Dobra ao meio |

## Versão 1: Lançador com carapaça

![Esboço da versão 1](esboco-v1.svg)

1,25 × 0,80 × 1,25 m, 0,70 m entre eixos.

**Porquê esta mistura**
- Lançar traz robótica com contas que cabem em 8 páginas: apontar, calcular o tiro, medir onde caiu e corrigir.
- Cobre a cerca toda, reage depressa (basta chegar a cerca de 5 m do ponto) e mantém os grânulos soltos no terreno.
- A carapaça da opção 1 tapa as rodas e tira o apoio fácil às cabras.
- Virar como um tanque dispensa quatro motores de direção. Em troca, gasta mais o solo e os pneus.

| Conta | Valor |
|---|---|
| Massa | 67,5 kg, com bateria de 1200 Wh e 3 kg de cheiro |
| Tombar de lado / com cabra de 50 kg em cima | 41° / 27° |
| Potência no plano / a subir 15° | 55 / 196 W |
| Binário por roda: subir 15° / rodar no lugar / degrau de 0,065 m | 12 / 18 / 24 Nm |
| Gasto em 8 h, com 7,1 km (a média simulada, com paragens, é 6,7 km) | 793 de 960 Wh |
| Autonomia sempre a andar | 6,9 h |
| Erro do tiro a 4 m / 5 m (5% na velocidade) | 0,35 / 0,44 m |

Escolher motores para cerca de 30 Nm de pico por roda, com o degrau como caso mais exigente.

### O degrau: porque o R6 passou para 0,06 m

Com atrito de 0,6 entre pneu e solo, o robô sobe degraus até cerca de **0,065 m**, e não 0,10 m. O limite são as rodas de trás; para 0,10 m era preciso um atrito de 0,87. É uma conta com degrau vertical, sem balanço e sem o pneu a deformar, por isso é pessimista para pedras arredondadas.

**Decidido:** R6 passa para 0,06 m e o robô contorna o que for maior, porque tem LiDAR. Rodas maiores ajudam pouco: com 0,5 m e a mesma distância entre eixos, 0,10 m ainda pede atrito de 0,78.

### Por onde anda

**Decidido pelo Francisco:** o robô é capaz de andar por dentro e por fora da cerca. O normal é por fora, a lançar para a linha; entra para encurtar caminho, contornar um obstáculo ou lançar de uma clareira, a 5 m ou mais das cabras. Anda onde tem GNSS e lança para debaixo das oliveiras, em vez de lá entrar.

### O que faz

**Decidido:** põe uma cerca base e depois acompanha a cabra mais próxima da linha, reforçando ali o cheiro, como um cão pastor. Pormenores e resultados na [simulação](../../simulacao/README.md).

### Como vê as cabras

**Decidido:** sem coleiras; o robô encontra as cabras sozinho, com câmara e LiDAR.

| Sensor | Pergunta a que responde | Limite |
|---|---|---|
| Câmara de cor | É uma cabra? | Cerca de 27 píxeis de altura a 40 m, 55 a 20 m |
| Câmara térmica | Há ali um animal, à sombra ou atrás de mato ralo? | Não distingue bem uma cabra de um cão |
| LiDAR | A que distância está? O que há no caminho? | Não sabe o que é; garante pelo menos uma linha na cabra até cerca de 17 m |

O robô junta os três: a câmara dá o nome e a direção, o LiDAR dá a distância. Depois segue cada cabra ao longo do tempo e lembra-se de onde a viu.

**Brinco (ideia do Francisco):** cada cabra leva um brinco com um código visual, para o robô saber qual é. Um código de 5 cm ocupa cerca de 9 píxeis a 10 m, o que é pouco para o ler; com zoom de 4 vezes ocupa cerca de 18 píxeis a 20 m, que é perto do mínimo. É por isso preciso uma câmara com zoom, e o brinco tem de estar virado para ela. Para escolher o cheiro por cabra não trouxe ganho na [simulação](../../simulacao/README.md), e para vigiar as teimosas foi pior do que seguir a cabra mais próxima da cerca, que não precisa de brinco. **Decidido:** o brinco serve só para contar o rebanho e dizer ao pastor qual falta.

Contas com suposições: cabra de 0,6 m, imagem de 1920 píxeis para 60°, LiDAR com 2° entre linhas. Para ver em volta são precisas várias câmaras ou uma que rode.

### Para o grupo decidir

1. O Pedro concorda com esta versão?
2. Que nome lhe dão?
