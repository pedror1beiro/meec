# Simulação do Pastor Químico (versão mínima)

29 de dezembro de 2026. Vista de cima, 40 cabras, 8 ha, dias de 8 h. Cada comando demora cerca de um minuto.

```
python -m venv .venv
.venv\Scripts\python -m pip install numpy matplotlib
.venv\Scripts\python pastor_sim.py --teste
.venv\Scripts\python pastor_sim.py
.venv\Scripts\python pastor_sim.py --suposicoes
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

![Quatro casos](estrategias.png)

Médias de 120 dias, diferentes dos usados para afinar o robô. Todos os casos com cheiro usam dois cheiros.

| Caso | Passagens | Cheiro | Distância |
|---|---|---|---|
| Sem cheiro, robô parado (controlo) | 326 ± 21 | 0 | 0 |
| Cerca completa que renova tarde, às 7,7 h (controlo: quase o mesmo cheiro da vigia) | 161 ± 12 | 1,85 kg | 1,5 km |
| **Ronda e vigia** | **129 ± 10** | **1,92 kg** | **6,7 km** |
| Cerca completa (renova às 4 h) | 121 ± 10 | 2,82 kg | 2,4 km |
| Só onde vê cabras: sem cerca base | 168 ± 13 | 1,0 kg | 8,9 km |
| Ronda e reforço: sem vigiar uma cabra | 138 ± 11 | 1,8 kg | 6,1 km |

"Passagem" é cada vez que uma cabra atravessa a linha; a mesma cabra pode contar várias vezes. O ± é o intervalo de confiança de 95%. As diferenças em baixo comparam os mesmos dias, por isso têm um ± mais pequeno.

1. **Com quase o mesmo cheiro, a ronda e vigia evita 32 ± 4 passagens por dia.** Mostra que decidir onde pôr o cheiro ajuda, e não só a quantidade.
2. **Face à cerca completa, gasta menos 32% de cheiro mas deixa passar mais 9 ± 4 cabras**, e o robô anda cerca de três vezes mais.
3. **Vigiar a cabra mais próxima evita 9 ± 3 passagens** face à ronda e reforço.
4. **O cheiro ajuda, mas não chega:** as passagens descem 60% face a não ter cheiro, e ainda passa cerca de 44% das tentativas.
5. **Não lançar a menos de 2 m de uma cabra quase não custa nada:** adia cerca de 3 tiros por dia e a contenção fica igual (0,2 ± 0,8).
6. **Parar 4 s para cada tiro custa 4 ± 2 passagens por dia** (129 em vez de 125), e 8 s custam 7 ± 3. Todos os casos já incluem os 4 s, menos os testes do brinco e das teimosas, em baixo, que são anteriores a esta paragem e à regra dos 2 m.

![Mapa em três instantes](mapa.png)

## O que muda quando mudamos as suposições

Ronda e vigia, 40 dias por caso (caso base nestes dias: 123 passagens, 1,9 kg, 6,8 km). Resultados em `resultados_suposicoes.csv`.

| Mudança | Passagens | Cheiro | Distância |
|---|---|---|---|
| Um só cheiro | 154 | 1,8 kg | 6,9 km |
| Sem habituação / habituação de 30% | 91 / 174 | 1,8 / 1,9 kg | 6,9 / 6,8 km |
| Marca dura 1 h em vez de 5 h | 190 | 2,3 kg | 7,5 km |
| Vê a 20 m / 80 m em vez de 40 m | 130 / 116 | 1,8 / 2,0 kg | 7,0 / 6,8 km |
| Anda só por fora | 125 | 1,8 kg | 6,8 km |

- A duração da marca e a habituação são o que mais pesa.
- Alternar dois cheiros evita 31 ± 7 passagens. Isto supõe que habituar-se a um cheiro não habitua ao outro.
- Andar por dentro quase não melhora a contenção (1,9 ± 1,7). Procurar o rebanho pelo meio do campo piora.
- Um robô que soubesse sempre onde estão as cabras teria cerca de 96 passagens com 1,2 kg, mesmo sem cerca base. Ver é o ponto crítico.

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
- Aqui o robô acompanha a cabra a 0,5 m/s, o que gastava mais do que a bateria de então (800 Wh úteis). Testámos de 0,1 a 0,5 m/s: a contenção quase não muda, por isso ficou 0,2 m/s, e o ganho não vem de andar mais.
- O teste usa uma só forma de escolher a cabra teimosa; outra podia dar melhor resultado.

Contar o rebanho e dar pela falta de uma cabra são usos do brinco que esta simulação não avalia. Resultados em `resultados_teimosas.csv`.

## Consequência para o robô

- **Bateria de 1200 Wh** (960 úteis): 793 Wh num dia de 7,1 km, com 17% de folga além da reserva. A média simulada, com paragens, é um pouco menor: 6,7 km. O pior de 120 dias gasta cerca de 830 Wh.
- **3 kg de cheiro:** o pior de 120 dias gasta 2,6 kg.
- **Ronda lenta (0,25 m/s):** a 0,5 m/s, o robô andava cerca de 9 km, contra 6,5 km.

## Suposições do modelo

- O rebanho vai para um ponto de pasto novo a cada 45 min, que às vezes fica fora da cerca. As cabras pastam a 0,2 m/s.
- Uma marca nova trava 95% das tentativas e perde metade da força em 5 h. Cada exposição tira 10% do efeito desse cheiro.
- Cada tentativa depende só da marca mais próxima. Quem é travado foge durante 5 min; quem passa é devolvido ao centro.
- A câmara vê para todos os lados, nunca se engana e nada lhe tapa a vista. O tiro acerta sempre.
- Sem vento, chuva, encosta, árvores nem recuperação da habituação.
