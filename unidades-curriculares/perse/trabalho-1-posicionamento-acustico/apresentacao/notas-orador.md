# Notas de orador

## Divisão

| Bloco | Slides | Quem | Tempo aprox. |
|---|---|---|---|
| Fundamentos: meio, tempo de voo, frequência, sensor | 01–05 | **Francisco** | 3 min |
| Os três sistemas: LBL, SBL, USBL | 06–10 | **Henrique** | 3 min |
| Limites na prática, aplicações, demo e conclusões | 11–15 | **Pedro** | 3 min + 2 min de demo |

Perguntas sobre o apêndice: A1 (filtro adaptado) Francisco · A2 (comparação vs profundidade) e A4 (variantes) Henrique · A3 (Kalman LBL + DVL) Pedro.

Total ≈ 11 min, abaixo do limite de 15 min.

## 01 · Capa

**Francisco**

Bom dia. O nosso tema é o posicionamento acústico subaquático: como se sabe onde está um ROV, um AUV ou um mergulhador quando não há GPS. Vamos falar das três famílias clássicas — Long, Short e Ultra-Short Baseline. A linha à direita é a velocidade do som medida por uma bóia Argo ao largo de Lisboa, em julho de 2025; a tracejada é o valor de 1500 m/s dos livros. A diferença entre as duas vai ser importante.

## 02 · Debaixo de água não há GPS: só o som chega longe

**Francisco**

Porquê som? A água do mar conduz eletricidade, cerca de 4 siemens por metro, e por isso absorve as ondas de rádio: a 10 kHz a onda perde a maior parte da energia em 2 a 3 metros, e quanto maior a frequência, pior. Não há GPS debaixo de água. A luz chega a dezenas de metros, em água limpa. O som, a 25 kHz, perde só cerca de 6 dB por quilómetro, por isso chega a vários quilómetros. Fica a ideia para o resto: o sistema mede tempos, e no USBL fases; a posição é uma conta feita a partir disso.

## 03 · Tudo começa num tempo de voo

**Francisco**

Os três sistemas medem o mesmo: o tempo de ida e volta de um impulso até um transponder, que responde após um atraso conhecido. Multiplicado pela velocidade do som, dá a distância. Mas a velocidade não é constante: depende da temperatura, da salinidade e da pressão. Calculámo-la com a equação de Mackenzie sobre perfis Argo reais ao largo de Lisboa. Todos ficam acima dos 1500: assumir 1500 encurta as distâncias cerca de meio por cento, 5 metros por quilómetro.

## 04 · Porquê 10–30 kHz: a absorção decide o alcance

**Francisco**

Porquê 10 a 30 kHz? Pela absorção, que cresce rapidamente com a frequência — quase com o quadrado até cerca de 30 kHz, e depois mais devagar por saturação da relaxação química: a 25 kHz são 6 dB por quilómetro, a 100 kHz já são 34. Fizemos o balanço do enlace com a equação do sonar, com o nível de fonte da Sonardyne, chirp de 10 kHz e 5 ms (17 dB de ganho), espalhamento esférico e ruído do mar medido. O alcance dá 6,3 km a 25 kHz; a Sonardyne especifica 7 km nessa banda — o modelo bate com o fabricante. Descer na frequência dá mais alcance, mas transdutores maiores e menos largura de banda. Nota: não inclui o ruído do próprio navio, que na prática reduz o alcance.

## 05 · O sensor: um transdutor piezoelétrico que emite e ouve

**Francisco**

O sensor destes sistemas é um transdutor piezoelétrico: o mesmo elemento emite e recebe. Perto da ressonância comporta-se como este circuito — a massa faz de bobina, a elasticidade de condensador, e a resistência representa a energia irradiada. Daqui saem três características. Trabalha perto da ressonância, e há um compromisso entre nível e largura de banda. A diretividade depende do tamanho face ao comprimento de onda. E os níveis: emite cerca de 190 dB, mas num hidrofone com sensibilidade de −200 dB re 1 V/µPa, 120 dB dão apenas 100 microvolts, por isso o pré-amplificador fica junto ao elemento.

*Passagem:* "Agora o Henrique mostra como estes tempos se transformam em posição nos três sistemas."

## 06 · Três sistemas: a baseline decide a precisão e a logística

**Henrique**

A classificação faz-se pela baseline, a distância entre as referências — de centímetros a quilómetros, por isso o eixo é logarítmico. O USBL tem os hidrofones a centímetros uns dos outros, num transceiver no casco: mede distância e ângulo, e o erro cresce com a distância. O SBL espalha os hidrofones pelo navio, a dezenas de metros: o erro cresce com a razão entre a distância e a baseline. O LBL usa transponders no fundo, a centenas de metros ou quilómetros: só mede distâncias e a precisão não depende da profundidade. Quanto maior a baseline, melhor a precisão — e mais trabalho a instalar. A última linha resume quando se usa cada um.

## 07 · LBL: distâncias a uma rede fixa no fundo

**Henrique**

No LBL instala-se uma rede de transponders no fundo, que tem de ser calibrada. O veículo interroga, cada transponder responde no seu código, e com as distâncias resolve-se a posição por mínimos quadrados. Dentro da rede a geometria é ótima — o mapa mostra o HDOP perto de 1 — e o erro horizontal fica nos 10 cm. Na vertical a geometria é má, por isso junta-se o sensor de pressão: de 66 para 5 cm. O preço é logístico: instalar, calibrar e recolher.

## 08 · SBL: a baseline vai para o navio, e o erro cresce com R / L

**Henrique**

No SBL os hidrofones vão para o navio, separados por dezenas de metros. Com o alvo longe, o que medem na prática é um ângulo, e o erro cresce com a razão entre a distância e a baseline: baseline maior, erro menor; alvo mais fundo, erro maior. Não precisa de nada no fundo, mas está limitado pelo tamanho do navio. Exemplos reais: 9 cm no SHARPS do ROV Jason, meio metro no SCINI, na Antártida, com um triângulo de 35 metros sobre o gelo.

## 09 · USBL: o ângulo mede-se pela fase, em centímetros de array

**Henrique**

O USBL mede a distância pelo tempo e a direção pela diferença de fase entre hidrofones a centímetros uns dos outros. A 25 kHz o comprimento de onda é 6 cm. O problema é que a fase só se mede módulo 2π: com elementos a meio comprimento de onda não há ambiguidade mas a precisão é fraca; afastando-os ganha-se precisão mas, como se vê a laranja, a mesma fase dá quatro ângulos possíveis. A solução é usar os dois pares: o curto escolhe a solução certa do longo.

## 10 · A posição USBL só é tão boa como a atitude do navio

**Henrique**

O que o transceiver mede está no referencial dele, preso a um navio que se mexe. Para chegar à Terra é preciso a calibração da montagem, a atitude do navio — roll, pitch e heading — e o GPS da antena. Qualquer erro de ângulo multiplica-se pela distância: com o alvo a 1800 m na horizontal, 0,1 grau de heading custa 3 metros e 1 grau custa 31. Por isso a calibração não é opcional.

*Passagem:* "O Pedro vai mostrar o que limita estes sistemas na prática."

## 11 · Ignorar a refração custa 0,35–1,1 % da distância

**Pedro**

O som não anda em linha reta: num mar estratificado curva para onde é mais lento. Fizemos ray tracing no perfil Argo real e comparámos com a linha reta: nos casos oblíquos o erro chega a 40 metros a 3 km, entre 0,35 e 1,1 por cento da distância — a mesma gama dos USBL comerciais típicos (perto da vertical cai abaixo de 0,1 %). Com ray tracing, mesmo usando um perfil de dez dias depois, cai até dez vezes — e cerca de 4,6 vezes nos percursos mais rasantes (500 m × 3 km). Afeta sobretudo o USBL, porque o que muda é o ângulo de chegada (θ medido à horizontal); a distância quase não muda.

## 12 · Sem calibração nem perfil medido, mandam os erros sistemáticos

**Pedro**

Este é o slide central. Num cenário fixo — alvo a 980 m de profundidade e 1800 m na horizontal (LBL 1 km com alvo fora da rede; SBL 30 m; USBL 3 cm, 25 kHz) — ligámos uma fonte de erro de cada vez, com o mesmo modelo da demo. O ruído teórico (Cramér-Rao) é mínimo no LBL e no SBL, mas num USBL de apenas 3 cm já chega a 4,7 m, por isso os sistemas comerciais usam arrays maiores. Com 10 cm de ruído de distância realista, o LBL fica nos 0,2 m, mas no SBL a 1,8 km já dá 9,6 m. Mesmo assim, sem calibração nem perfil medido, os erros sistemáticos dominam: não medir o perfil custa 9 a 13 m (e no USBL os 11 m escondem um cancelamento entre +22 m de refração e −11 m de escala, assumindo c(0) local conhecido; sem c(0) seriam −21 m), ignorar a refração custa 22 m ao USBL e 1 grau de heading custa 31 m — é isso que separa os 0,04 % das fichas técnicas dos 0,5 a 2 % reais. (Nota Q&A: o LBL dá 9,4 m porque o alvo está fora da rede de 1 km; dentro dela, em (300, 200), dá 1,2 m.)

## 13 · Onde se usa: quase todo o trabalho subaquático com posição

**Pedro**

Onde é que isto se usa? Em quase todo o trabalho subaquático que precisa de posição. Na indústria offshore, para colocar estruturas e cabos e como referência do posicionamento dinâmico dos navios. Na robótica, para corrigir a deriva da navegação inercial dos AUVs e ROVs. Na ciência, em levantamentos do fundo e até debaixo do gelo. Em busca e arqueologia, e em mergulho e defesa. Três marcos históricos: em 1963 um SBL guiou o Trieste na busca do submarino Thresher; em 1966 ajudou a recuperar a bomba de Palomares; em 1998 uma rede LBL a mais de 5 km de profundidade apoiou a expedição ao submarino I-52.

## 14 · Demo ao vivo: três alterações, três erros

**Pedro**

Agora a demo, ao vivo no MATLAB — também corre no Octave. Já arranca no cenário do quadro anterior: alvo em (1500, 1000) m, perfil Argo exato e ray tracing ativo. Primeiro, trocar o perfil exato pelo valor de 1500 m/s: os três sistemas ganham 9 a 13 metros. Segundo, voltar ao perfil certo e passar de raio curvo para linha reta: só o USBL se mexe, cerca de 22 metros. Terceiro, subir o heading de 0,1 para 1 grau: o LBL fica igual, o viés do SBL e do USBL passa de 3 para 31 metros (no painel, o erro total do USBL passa de 5,6 para 31,8 m por incluir o ruído).

## 15 · Conclusões

**Pedro**

Três ideias para fechar. Primeira: os três medem tempos de voo, por isso a velocidade do som é tão importante como o hardware. Segunda: a baseline decide a geometria — o LBL tem precisão constante, o SBL e o USBL pioram com a distância, e a escolha é entre precisão e logística. Terceira: sem calibração nem perfil medido, mandam os erros sistemáticos (refração, heading, velocidade do som), muito acima do ruído típico. Obrigado; ficamos abertos a perguntas.

## A1 · Filtro adaptado: o pico dá o tempo, a fase dá o ângulo

**Francisco**

Se perguntarem como se mede o tempo de chegada: o transponder emite um chirp, um varrimento de frequência, e o recetor correlaciona o sinal recebido com uma cópia — o filtro adaptado. Em cima, o sinal no hidrofone, com o chirp escondido no ruído; em baixo, a saída, com um pico estreito. A posição do pico dá o tempo; a fase no pico, comparada entre hidrofones, dá o ângulo no USBL. Com 10 kHz de banda e 5 ms de duração o ganho é 17 dB e a resolução 7,5 cm. O limite de Cramér-Rao dá a melhor precisão possível de tempo para um dado SNR e largura de banda — é o que usámos na linha de ruído do orçamento de erro.

## A2 · Erro em função da profundidade, com o mesmo ruído para todos

**Henrique**

Se perguntarem como se comparam com números: Monte Carlo com o mesmo ruído de distância para todos. O LBL é uma linha horizontal, 10 cm a qualquer profundidade. SBL e USBL crescem proporcionalmente à profundidade; a posição de cada reta depende da baseline ou da precisão angular. Este modelo não tem refração nem atitude — é a geometria pura; o quadro de erros no corpo da apresentação acrescenta esses efeitos.

## A3 · LBL + DVL num filtro de Kalman: lento e certo + rápido e suave

**Pedro**

Os fixes acústicos são lentos e têm outliers, mas não derivam; o DVL, que mede a velocidade em relação ao fundo, é rápido e suave mas deriva. Um filtro de Kalman junta os dois — foi o que o WHOI mostrou com o ROV Jason. Na nossa simulação, um veículo em vaivém durante cerca de uma hora: só com DVL, com um pequeno viés, acaba 23 metros fora. O LBL ponto a ponto tem mediana de 64 centímetros, mas com 10 por cento de respostas por multipercurso o RMS sobe para 9,8 metros. O filtro estendido, com um teste qui-quadrado sobre a inovação para rejeitar outliers, fica em 21 centímetros e ainda estima o viés do DVL. (Nota: estes valores são de uma corrida em MATLAB R2023b; no GNU Octave, com a mesma semente, o gerador aleatório dá uma realização ligeiramente diferente — ~26 m no DVL, ~10 m no LBL e ~0,20 m no EKF, com exatamente a mesma conclusão.)

## A4 · Variantes: inverter quem emite e quem ouve

**Henrique**

Se houver perguntas sobre variantes. No GIB, o LBL fica à superfície: quatro bóias com GPS ouvem um pinger no alvo e mandam os tempos por rádio — foi estudado aqui em Portugal, no IST. No OWTT, com relógios sincronizados, mede-se só o tempo de ida: o veículo apenas ouve, por isso um farol serve quantos veículos se quiser. No USBL invertido, o array vai no veículo, que calcula a sua própria posição, o que é útil para docking e, com relógios atómicos de chip, para frotas de AUVs pequenos. As tendências são sinais de banda larga codificados, localização cooperativa entre veículos, USBL de baixo custo — já há um baseado em Raspberry Pi com precisões de 0,1 por cento — e calibração automática.

## A5 · Referências

**Pedro**

Lista de fontes. Os links completos estão na base técnica e no README do repositório.
