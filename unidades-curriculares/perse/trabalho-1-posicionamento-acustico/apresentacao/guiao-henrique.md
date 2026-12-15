# Guião do Henrique · slides 06–10

**Tempo:** cerca de 35 s por slide, 3 min no total.
**Entrada:** o Francisco acaba no slide 05 com *"Agora o Henrique mostra como estes tempos se transformam em posição nos três sistemas."*
**Saída:** no fim do slide 10, passas ao Pedro.

> Os textos entre aspas são para dizer. O que está em *itálico entre parênteses* é o que fazes. Não é preciso decorar palavra a palavra: decora a **ideia** e os **números** de cada slide.

---

## 06 · Três sistemas: a baseline decide a precisão e a logística

> "Obrigado, Francisco. Agora que sabemos medir tempos, vamos ver como se transformam em posição.
>
> Os três sistemas distinguem-se pela **baseline**, a distância entre as referências que ouvem o som. Vai de centímetros a quilómetros, por isso o eixo é logarítmico.
>
> *(aponta para cada barra, da esquerda para a direita)*
> No **LBL** os transponders ficam no fundo do mar, a centenas de metros ou quilómetros. Só mede distâncias, e a precisão não depende da profundidade.
> No **SBL** os hidrofones espalham-se pelo navio, a dezenas de metros, e o erro cresce com a razão entre a distância e a baseline.
> No **USBL** os hidrofones estão a poucos centímetros, todos num transceiver no casco do navio. Mede distância e ângulo, e o erro cresce com a distância.
>
> *(aponta para a tabela)* A regra é esta: quanto maior a baseline, melhor a precisão, e mais trabalho a instalar. A última linha diz quando usar cada um. Vamos vê-los um a um, por esta ordem."

**Para perceberes o que dizes**
- **Baseline:** a distância entre os "ouvidos" do sistema. Quanto mais afastados estão, melhor se localiza o som, tal como duas orelhas mais afastadas ouviriam melhor de onde vem um barulho.
- **Eixo logarítmico:** cada risco vale 10 vezes o seguinte (10 km, 1 km, 100 m, …). Assim cabem quilómetros e centímetros no mesmo desenho. Vai do maior para o menor para seguir a ordem dos slides: LBL, SBL, USBL.
- **A tabela:**
  - **ONDE** fica o equipamento.
  - **MEDE** o quê.
  - **ERRO** do que depende.
  - **USAR** quando faz sentido:
    - LBL para máxima precisão num local fixo;
    - SBL quando não se quer pôr nada no fundo;
    - USBL para seguir um robô a partir do navio.
- **"A razão entre a distância e a baseline"** é o **R / L** do slide 08, aqui ainda dito em palavras.

**Números a saber**
- LBL: 100 m – 6 km.
- SBL: 20–50 m.
- USBL: centímetros.

**Pergunta provável**
- *"Então porque não se usa sempre o LBL?"* Porque é preciso instalar, calibrar e depois recolher os transponders do fundo, o que custa dias de navio. O USBL instala-se num dia e acompanha o navio para onde ele for.

---

## 07 · LBL: distâncias a uma rede fixa no fundo

> "Começo pelo **LBL**. *(aponta para os passos 1, 2 e 3, à direita)* Instalam-se pelo menos três transponders no fundo e calibra-se a posição de cada um. O veículo interroga, cada transponder responde no seu código, e com as distâncias calcula-se a posição por **trilateração**.
>
> *(aponta para o esquema)* Simulámos um veículo a fazer esta trajetória, com o fundo a 500 metros. Na zona verde, dentro da rede, a geometria é ótima.
>
> *(aponta para os números)* O erro horizontal fica nos **10 centímetros**. Na vertical a geometria é má, por isso junta-se um sensor de pressão: o erro passa de 66 para **5 centímetros**.
>
> O preço é logístico: instalar, calibrar e recolher a rede."

**Para perceberes o que dizes**
- **Transponder:** uma "bóia" presa no fundo. Quando ouve o veículo chamar, responde com um sinal que é só dele.
- **Trilateração:** com as distâncias a três pontos conhecidos, só há um sítio onde o veículo pode estar. É o mesmo princípio do GPS.
- **Geometria ótima:** quer dizer como os transponders estão colocados à volta do veículo.
  - Cada distância tem um pequeno erro, por isso em vez de uma linha fina há uma *faixa*. A posição é onde as faixas se cruzam.
  - Se os transponders estão em direções bem diferentes, as faixas cruzam-se quase em ângulo reto e a zona de cruzamento é um quadradinho pequeno: **geometria ótima**.
  - Se estão quase todos do mesmo lado, as faixas cruzam-se de raspão e a zona é um losango comprido: **geometria má**.
- **HDOP** (*Horizontal Dilution of Precision*) é o número que mede isto. O GPS usa o mesmo conceito.
  - **HDOP ≈ 1:** o erro de posição ≈ o erro de distância (0,1 m → 10 cm).
  - **HDOP = 3:** o erro fica três vezes maior.
  - **No slide:** dentro da rede o veículo está "rodeado" e o HDOP fica abaixo de 1,2, que é a **zona verde**. Fora da rede os transponders ficam todos do mesmo lado e o HDOP sobe.
- **Porque é que a vertical é má:** é o mesmo problema visto de lado. Os transponders estão todos no fundo, por baixo do veículo, nunca por cima, por isso subir ou descer quase não muda as distâncias. O sensor de pressão mede a profundidade diretamente.

**Números a saber**
- Erro horizontal: 10 cm.
- Erro vertical: 5 cm com sensor de pressão, 66 cm sem ele.
- Fundo a 500 m.
- Ruído de distância: 0,1 m.
- Zona verde: HDOP < 1,2.

**Pergunta provável**
- *"O que é geometria ótima?"* Os transponders rodeiam bem o veículo, por isso o erro de distância não é amplificado na posição: o HDOP fica perto de 1.

---

## 08 · SBL: a baseline vai para o navio, e o erro cresce com R / L

> "No **SBL** a baseline sai do fundo e vai para o navio. *(aponta para os hidrofones no casco)* Os hidrofones ficam no casco, a 20 a 50 metros uns dos outros.
>
> Com o alvo longe, o que eles medem na prática é um **ângulo**, e o erro cresce com **R sobre L**: a distância ao alvo a dividir pela baseline.
>
> *(aponta para ÷ 2,5 e × 2)* Se a baseline passar de 20 para 50 metros, o erro cai 2,5 vezes. Se o alvo estiver ao dobro da profundidade, o erro duplica.
>
> Não precisa de nada no fundo, mas está limitado pelo tamanho do navio. *(aponta para Na prática)* Exemplos reais: **9 centímetros** no SHARPS do ROV Jason, e cerca de **meio metro** no SCINI, na Antártida, com um triângulo de 35 metros sobre o gelo."

**Para perceberes o que dizes**
- **A fórmula pequena:** σ<sub>lateral</sub> ≈ (R / L) · c · σ<sub>Δt</sub> / cos θ
  - **R:** distância do navio ao alvo, em linha reta. São as linhas laranja do desenho.
  - **L:** a baseline, a distância entre os hidrofones no casco (20–50 m). Está marcada por baixo do barco.
  - **θ ("teta"):** o ângulo de chegada do som. Com o alvo por baixo, cos θ ≈ 1 e esse termo quase não conta; com o alvo muito de lado, o erro aumenta.
  - **c:** a velocidade do som na água, ≈ 1500 m/s.
  - **σ<sub>Δt</sub>:** o erro na diferença de tempos de chegada entre hidrofones. O σ ("sigma") quer dizer erro.
  - **σ<sub>lateral</sub>:** o erro da posição, ou seja, o resultado.
  - **A ideia:** c · σ<sub>Δt</sub> é o erro de tempo convertido em metros, e R / L é o fator que o amplifica.
- **Porque "na prática mede um ângulo":** com o alvo muito longe, o som chega aos hidrofones quase em linhas paralelas. Só a pequena diferença entre os tempos de chegada diz de que direção vem o som.
- **R / L, como as orelhas:** quanto mais longe o alvo e mais juntos os hidrofones, mais um pequeno erro de tempo vira um grande erro de posição. Com a cabeça mais larga, localizavas melhor um som distante.
- **÷ 2,5:** 50 / 20 = 2,5. **× 2:** com o dobro da profundidade, R duplica e o erro também.
- **Os exemplos:**
  - **SHARPS:** o sistema usado com o ROV Jason (WHOI).
  - **SCINI:** um ROV pequeno debaixo do gelo da Antártida, com os hidrofones em buracos no gelo, num triângulo de 35 m. Tem mais erro porque o triângulo é pequeno face à distância.

**Números a saber**
- L = 20–50 m.
- ÷ 2,5.
- × 2.
- SHARPS: 9 cm.
- SCINI: 54 cm.

**Pergunta provável**
- *"Qual é a diferença entre o SBL e o USBL, se os dois estão no navio?"* No SBL os hidrofones estão **espalhados pelo casco**, a dezenas de metros; no USBL estão **todos juntos numa caixa**, a centímetros. O SBL é mais preciso, mas obriga a instalar e calibrar vários pontos no navio.

---

## 09 · USBL: o ângulo mede-se pela fase, em centímetros de array

> "No **USBL** tudo cabe numa caixa. *(aponta para o desenho)* Um só transceiver no casco, com os hidrofones a centímetros uns dos outros, mede a distância R pelo tempo de voo e o ângulo θ pela **diferença de fase** entre hidrofones. A 25 kHz o comprimento de onda é 6 centímetros.
>
> O problema é que a fase só se mede **até uma volta**, módulo 2π. *(aponta para a curva verde)* Com os hidrofones a meio comprimento de onda não há ambiguidade, mas a precisão é fraca. *(aponta para as curvas laranja)* Afastando-os ganha-se precisão, mas a mesma fase medida dá **quatro ângulos possíveis**.
>
> *(aponta para a faixa verde)* A solução é usar os dois pares: o curto escolhe a solução certa do longo."

**Para perceberes o que dizes**
- **O desenho:** é o mesmo navio do slide 08, mas em vez de três hidrofones espalhados pelo casco há **um só transceiver** (o retângulo azul). A linha até ao alvo é a distância R; o ângulo θ é medido a partir da vertical. Compara com o 08: a baseline encolheu de dezenas de metros para centímetros.
- **Fase:** o som é uma onda que sobe e desce. Se chega a um hidrofone um pouco antes do que ao outro, os dois "veem" a onda em pontos diferentes do ciclo. Essa diferença diz de que lado vem o som.
- **Módulo 2π:** uma volta completa (360°) é igual a voltar ao início, por isso 30°, 30° + 360° e 30° + 720° parecem iguais. Funciona como um relógio sem ponteiro das horas: vês "10 minutos", mas não sabes se são 2h10 ou 3h10.
- **O gráfico:**
  - eixo de baixo: o ângulo de onde vem o som;
  - eixo da esquerda: a fase medida;
  - tracejado horizontal: a fase que se mediu de facto.
- **As duas curvas:**
  - **Par curto (verde, d = λ/2 = 3 cm):** a curva é suave e cruza o tracejado uma só vez, por isso há uma resposta. É pouco precisa, porque um pequeno erro de fase muda muito o ângulo.
  - **Par longo (laranja, d = 2λ = 12 cm):** as curvas são inclinadas e precisas, mas cruzam o tracejado 4 vezes. Há 4 ângulos possíveis.
- **A solução:** o par curto diz "o alvo está mais ou menos ali", que é a faixa verde. Dos 4 pontos laranja escolhe-se o que cai dentro da faixa (o círculo preto). Fica-se com a precisão do longo sem a ambiguidade.

**Números a saber**
- λ = 6 cm a 25 kHz (λ = c / f = 1500 / 25 000).
- Par curto: 3 cm.
- Par longo: 12 cm.
- 4 soluções possíveis.
- A precisão melhora 12 / 3 = **4 vezes**, que é o d₂ / d₁ do slide.

**Pergunta provável**
- *"Porque não se usa só o par longo?"* Porque não se saberia qual dos 4 ângulos é o verdadeiro. O par curto serve só para desempatar.

---

## 10 · A posição USBL só é tão boa como a atitude do navio

> "Mas o que o transceiver mede está no **referencial dele**, preso a um navio que se mexe. *(aponta para os passos 1 a 4, de cima para baixo)* Para chegar à Terra junta-se a calibração da montagem no casco, a atitude do navio (roll, pitch e heading) e o GPS da antena.
>
> *(aponta para o esquema)* E qualquer erro de ângulo multiplica-se pela distância: com o alvo a 1800 metros, **0,1 grau** de heading custa **3 metros**, e **1 grau** custa **31**.
>
> Por isso, no USBL, a calibração não é opcional.
>
> O Pedro vai agora mostrar o que limita estes sistemas na prática."

**Para perceberes o que dizes**
- **Referencial dele:** o transceiver diz "o alvo está 30° à minha direita". Mas a "direita" dele depende de para onde o navio aponta e de como está inclinado.
- **Os 4 passos:**
  1. **Transceiver:** mede distância e direção.
  2. **Montagem:** o transceiver nunca fica perfeitamente alinhado no casco, e esse desvio mede-se numa calibração.
  3. **Atitude:**
     - **roll:** balanço de lado;
     - **pitch:** balanço de proa à popa;
     - **heading:** para onde aponta a proa.

     Estes ângulos vêm do sensor de movimento (MRU) e da girobússola.
  4. **GNSS:** o GPS dá a posição da antena e tudo passa para coordenadas na Terra.
- **O esquema:** a linha preta é a direção verdadeira até ao alvo. A tracejada azul é a direção com um pequeno erro de heading (δψ, "delta psi"). Lá ao fundo, esse pequeno ângulo vira vários metros ("erro").
- **A conta:** erro ≈ distância × ângulo em radianos.
  - 1° = 0,0175 rad, logo 1800 × 0,0175 ≈ **31 m**.
  - 0,1° dá dez vezes menos, **≈ 3 m**.
- **Liga ao slide 06:** no USBL o erro cresce com a distância. No LBL isto não acontece.

**Números a saber**
- 1800 m.
- 0,1° → 3,1 m.
- 1° → 31 m.
- 1° = 0,0175 rad.

**Perguntas prováveis**
- *"Como se calibra?"* Fixa-se um transponder no fundo e o navio passa à volta dele em várias direções. Como o transponder não se mexe, as diferenças entre as posições medidas mostram o desvio da montagem.
- *"O LBL tem este problema?"* Não. O LBL só mede distâncias a pontos fixos no fundo, por isso a orientação do navio não entra nas contas.
- *"E o roll e o pitch?"* Têm o mesmo efeito: erro ≈ distância × ângulo. O heading é só o exemplo mais simples de desenhar.

---

## Cábula (uma linha por slide)

| Slide | Frase-chave | Números |
|---|---|---|
| 06 | Maior baseline → mais precisão, mais trabalho (LBL → SBL → USBL) | 100 m–6 km · 20–50 m · cm |
| 07 | LBL: só distâncias a uma rede fixa; geometria ótima dentro da rede | 10 cm horiz. · 5 cm vert. (66 sem pressão) · HDOP < 1,2 |
| 08 | SBL: erro ∝ R / L | ÷ 2,5 · × 2 · 9 cm · 54 cm |
| 09 | USBL: fase → ângulo; dois pares contra a ambiguidade | λ = 6 cm · 4 soluções · 4× precisão |
| 10 | Erro de ângulo × distância = metros; calibrar é obrigatório | 0,1° → 3 m · 1° → 31 m |
