# Lançador

Contas em [`contas_lancador.py`](contas_lancador.py). **S** = suposição.

**Decidido pelo Francisco:** duas rodas a girar, como nas máquinas de lançar bolas de ténis. A força muda-se só com a rotação, o que serve para tiros de 2 a 5 m e para corrigir o tiro seguinte.

## Mecanismo

![Percurso da bola](lancador.svg)

Cada cheiro tem o seu conjunto completo, para não se misturarem (R4). O tubo está sempre cheio: o disco avança uma cova, entra uma bola em baixo e sai outra em cima. Basta um motor por cheiro para dosear e alimentar.

A torre não dá a volta completa, por causa do mastro. Por isso o tubo pode ser flexível e torcer com ela, sem junta rotativa.

## Calcular o tiro

Sem ar, a 45° e a partir da altura *h* = 0,90 m, a velocidade para cair à distância *d* é:

> v = d · √( g / (d + h) )

A 4 m: v = 4 · √(9,81 / 4,9) = **5,7 m/s**. Com a resistência do ar são 5,8 m/s, só mais 2%.

As rodas têm raio *R* = 0,03 m e a bola sai a 90% da velocidade da borda (**S**):

> rotação = v / (0,9 · R) = 5,8 / 0,027 = 214 rad/s ≈ **2050 rpm**

![Voo e correção](tiro.png)

| Distância | Velocidade | Rotação | Tempo no ar |
|---|---|---|---|
| 2 m | 3,7 m/s | 1300 rpm | 0,8 s |
| 3 m | 4,8 m/s | 1700 rpm | 0,9 s |
| 4 m | 5,8 m/s | 2050 rpm | 1,0 s |
| 5 m | 6,6 m/s | 2350 rpm | 1,1 s |

**Parar para lançar (decidido pelo Francisco).** Se lançasse a andar a 0,5 m/s, a bola levava a velocidade do robô e, a 4 m, caía 0,5 m mais à frente. Era preciso compensar na mira. Parado, a bola vai para onde o cano aponta e a câmara vê a queda sem tremer.

**Quanto custa parar:** cerca de 4 s por tiro (**S**: travar, lançar, ver cair e arrancar). Na simulação, nos mesmos 120 dias, face a lançar a andar:

| Paragem por tiro | Passagens por dia | Diferença |
|---|---|---|
| 0 s | 125 | |
| 4 s | 129 | +4 ± 2 |
| 8 s | 133 | +7 ± 3 |

A diferença aparece sobretudo em sítios ainda sem marca, porque a primeira volta à cerca demora mais.

**Força e energia:** a bola precisa de 5 N durante 22 mm. Cada tiro tira 5% de velocidade às rodas, e um motor de 10 W repõe-na em centésimos de segundo. As rodas gastam cerca de 0,6 Wh por dia, mesmo a arrancar do zero em cada tiro.

## Corrigir com a câmara

A câmara vê onde a bola caiu. O robô corrige **30% do erro** na velocidade e na mira do tiro seguinte. Não corrige tudo de uma vez porque parte do erro é acaso, e assim não anda atrás dele.

Teste (figura b): rodas mal calibradas em 8% e vento lateral constante de 3 m/s, que o robô não conhece (**S**).

| Tiro de 4 m | Erro em 95% dos tiros |
|---|---|
| Sem correção | 1,1 m |
| Com correção, 1.º tiro | 1,0 m |
| Com correção, a partir do 5.º | menos de 0,5 m |
| Com correção, a partir do 10.º | cerca de 0,37 m |

Por isso, cada cano dá cerca de **10 tiros de acerto** no início do dia, para sítios da cerca que vão ser marcados de qualquer forma. Este erro é só do lançador: não inclui a localização nem o rolar da bola.

### E se a bola não se vir na erva?

**Assumimos que muitas vezes não se vê:** tem 17 mm e a cor da terra. A tabela de cima só vale para tiros em que se vê a queda. Há duas soluções, **por escolher**:

| | A. Acertar em chão limpo | B. Ver a bola no ar |
|---|---|---|
| Como | No início do dia, lança cerca de 10 bolas por cano para terra batida, onde se veem, e guarda a correção. Depois, o sensor à saída mede a velocidade de cada bola e o robô acerta a rotação | A câmara segue a bola durante o voo e calcula onde ela vai cair. Bola de cor viva |
| Peças novas | Nenhuma | Câmara rápida virada para o tiro |
| Corrige as rodas | Sim | Sim |
| Corrige o vento | Só o que havia no acerto; repete-se se mudar | Sim, em cada tiro |
| Ponto fraco | Precisa de um sítio limpo. A 4 m, 5 m/s de vento que não estava lá desviam 0,22 m de lado ou 0,43 m de frente | A bola tem cerca de 8 píxeis a 4 m (1920 píxeis para 60°) e pode perder-se contra o fundo |

Nenhuma das duas vê a bola a rolar depois de cair.

## O que pode falhar

- **Rajadas:** a correção aprende um vento constante, não uma rajada. A 4 m, 5 m/s de frente encurtam o tiro 0,43 m. Com vento forte, o robô aproxima-se: a 2 m são 0,20 m.
- **Mudar de direção:** o teste lança sempre para o mesmo lado. O vento tem de ser guardado em relação ao terreno, e não à torre.
- **Bolas presas:** se o sensor não vir sair a bola, o disco recua uma cova e tenta outra vez. Ao fim de 3 tentativas, avisa (**S**).
- **Argila a partir ou a sujar as rodas:** só se sabe testando. As rodas são de borracha e o depósito é tapado, para não entrar humidade.

## Perguntas prováveis na defesa

- **Porquê 45°, e fixo?** Decidido pelo Francisco: poupa um motor, e a bola cai mais a pique do que num tiro rasteiro, por isso deve rolar menos (falta medir). Se houver ramos, o robô procura outro sítio. É também perto do ângulo que pede menos velocidade, e um erro de 1° no ângulo muda o alcance só 2 cm. O que manda é o erro da velocidade.
- **Porque não uma mola?** Mudar a força é mais difícil, e aqui muda em cada tiro.
- **Como sabe a que distância está o alvo?** Escolhe um ponto do mapa e subtrai a sua própria posição, dada pelo EKF.
- **É perigoso?** A bola leva 0,11 J a 5 m, mas não se lança na direção de pessoas nem com cabras perto.
