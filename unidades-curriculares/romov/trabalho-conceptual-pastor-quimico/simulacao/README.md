# Simulação do Pastor Químico (versão mínima)

29 de dezembro de 2026. Vista de cima, 40 cabras, 8 ha, dias de 8 h, 40 dias simulados por caso. Demora cerca de um minuto.

```
python -m venv .venv
.venv\Scripts\python -m pip install numpy matplotlib
.venv\Scripts\python pastor_sim.py --teste
.venv\Scripts\python pastor_sim.py
.venv\Scripts\python pastor_sim.py --brinco
.venv\Scripts\python pastor_sim.py --teimosas
```

**O comportamento das cabras é inventado.** Os resultados servem para comparar estratégias, não para prever quantas cabras fogem.

## O que o robô sabe

Só o que vê. A câmara reconhece cabras até 40 m (suposição), e ele lembra-se durante 20 min de onde viu cada uma. Não há coleiras.

## Comportamento escolhido: ronda e vigia

1. **Ronda:** dá uma volta por fora e põe a cerca base, com os dois cheiros alternados.
2. **Vigia:** acompanha, a 0,2 m/s, a cabra que está mais perto da linha.
3. **Reforço:** renova as marcas à frente dela com mais de 1,5 h, e as que têm mais de 4 h junto às outras cabras que vê.
4. **Procura:** se não vê nenhuma, continua a ronda a 0,25 m/s.

## Resultados

![Quatro estratégias](estrategias.png)

| Estratégia, com 2 cheiros | Passagens | Cheiro | Distância |
|---|---|---|---|
| Cerca completa: todas as marcas, renovadas | 118 ± 20 | 2,8 kg | 2,3 km |
| Só onde vê cabras: sem cerca base | 164 ± 24 | 1,0 kg | 9,4 km |
| Ronda e reforço: cerca base, sem vigiar uma cabra | 132 ± 21 | 1,8 kg | 6,5 km |
| **Ronda e vigia** | **124 ± 21** | **1,9 kg** | **7,1 km** |

"Passagem" é cada vez que uma cabra atravessa a linha; a mesma cabra pode contar várias vezes. O ± é o intervalo de confiança de 95%. Há cerca de 300 tentativas por dia.

1. **Ronda e vigia gasta menos 35% de cheiro do que a cerca completa.** Deixa passar talvez mais algumas cabras (6 ± 7 por dia, diferença não clara).
2. **Vigiar a cabra mais próxima evita 8 ± 5 passagens** face à ronda e reforço. Repetido em 80 dias novos: 9 ± 3.
3. **Alternar dois cheiros evita 28 ± 7 passagens.** Isto supõe que habituar-se a um cheiro não habitua ao outro.
4. **Ver é o ponto crítico.** Um robô que soubesse sempre onde estão as cabras teria 91 passagens com 1,2 kg, mesmo sem cerca base.
5. **Andar por dentro não melhora a contenção** (diferença de 0,5 ± 1,3). Procurar o rebanho pelo meio do campo piora (mais 20 ± 14).
6. **O cheiro sozinho não chega:** passa cerca de 42% das tentativas.

![Mapa em três instantes](mapa.png)

## O que muda quando mudamos as suposições

Caso base: ronda e vigia, 2 cheiros (124 passagens, 1,9 kg, 7,1 km).

| Mudança | Passagens | Cheiro | Distância |
|---|---|---|---|
| Sem habituação / habituação de 30% | 88 / 174 | 1,9 / 1,9 kg | 7,1 / 7,2 km |
| Marca dura 1 h em vez de 5 h | 196 | 2,3 kg | 7,8 km |
| Vê a 20 m / 80 m em vez de 40 m | 126 / 112 | 1,7 / 2,0 kg | 7,3 / 7,1 km |

A duração da marca e a habituação são o que mais pesa. Todos os casos estão em `resultados.csv`.

## Brinco: vale a pena conhecer cada cabra?

Cada cabra tem um brinco que a câmara lê. O robô regista que cheiro travou cada uma, escolhe o cheiro para as que estão a chegar e pode trocar uma marca que já não funciona com elas. 80 dias por caso, mesmos dias com e sem brinco. Este teste foi feito com a ronda e reforço.

| Cabras | Sem brinco | Com brinco (lido a 20 m) | Diferença |
|---|---|---|---|
| Todas iguais | 131 | 130 | -1,6 ± 1,5 |
| Cada uma habitua-se ao seu ritmo | 129 | 128 | -0,8 ± 1,2 |

**Escolher o cheiro por cabra quase não ajuda** (cerca de 1% menos passagens, e o robô anda mais 0,3 km). Ler o brinco a 40 m também não muda. Explicação provável, não testada: alternar os cheiros já reparte as exposições, e as cabras chegam em grupo, por isso a marca nunca é só para uma.

Resultados em `resultados_brinco.csv`.

## Vigiar as teimosas

Algumas cabras tentam sempre sair. Depois da cerca base, o robô acompanha uma cabra e renova mais cedo as marcas à frente dela. 60 dias por caso.

| Quem o robô acompanha | Passagens, 5 teimosas em 40 | 2 teimosas | Nenhuma | Distância |
|---|---|---|---|---|
| Ninguém em especial (ronda e reforço) | 197 | 153 | 127 | 6,2 a 6,5 km |
| A mais teimosa, pelo brinco | 189 | 148 | 121 | 5,9 a 6,1 km |
| **A mais próxima da cerca, sem brinco** | **182** | **142** | **115** | 7,6 a 7,8 km |

- **Saber onde está a cabra vale mais do que saber quem é.** Com 5 teimosas, seguir a mais próxima evita 15 ± 4 passagens; o brinco evita 8 ± 4.
- O ganho do brinco não vem da identidade: é parecido (6 ± 4) quando não há teimosas.
- Aqui o robô acompanha a cabra a 0,5 m/s, o que gasta mais do que os 800 Wh úteis. Testámos de 0,1 a 0,5 m/s: a contenção quase não muda, por isso ficou 0,2 m/s, e o ganho não vem de andar mais.
- O teste usa uma só forma de escolher a cabra teimosa; outra podia dar melhor resultado.

Contar o rebanho e dar pela falta de uma cabra são usos do brinco que esta simulação não avalia. Resultados em `resultados_teimosas.csv`.

## Consequência para o robô

- **Bateria de 1000 Wh** (800 úteis): um dia médio gasta 782 Wh. É justo: nos piores dias chega a cerca de 815 Wh e entra um pouco na reserva de 20%.
- **2,5 kg de cheiro:** chega para quase todos os dias. O pior de 120 dias gastava 2,6 kg.
- **Ronda lenta (0,25 m/s):** a 0,5 m/s, o robô andava cerca de 9 km e não cabia na bateria.

## Suposições do modelo

- O rebanho vai para um ponto de pasto novo a cada 45 min, que às vezes fica fora da cerca. As cabras pastam a 0,2 m/s.
- Uma marca nova trava 95% das tentativas e perde metade da força em 5 h. Cada exposição tira 10% do efeito desse cheiro.
- Cada tentativa depende só da marca mais próxima. Quem é travado foge durante 5 min; quem passa é devolvido ao centro.
- A câmara vê para todos os lados, nunca se engana e nada lhe tapa a vista. O tiro acerta sempre.
- Sem vento, chuva, encosta, árvores nem recuperação da habituação.
