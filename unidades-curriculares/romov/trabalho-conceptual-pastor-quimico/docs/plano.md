# Pastor Químico: plano de trabalho

## A ideia central

**Um robô que contém o rebanho com cercas de cheiro.** Deposita pequenas marcas no terreno e decide onde, quando e que cheiro usar, conforme a posição das cabras.

**Pergunta do relatório (provisória):** *como conter o rebanho com o mínimo de cheiro, antes que as cabras deixem de lhe ligar?*

Porquê marcas e não libertar cheiro para o ar: uma nuvem desaparece em segundos com vento, enquanto uma marca continua a emitir. A base sobre cheiros, duração e habituação está em [`cheiros.md`](cheiros.md).

**Foco atual: o robô.** A pergunta fecha-se na fase 2; as escolhas da plataforma servem para qualquer versão dela.

## Decisões a fechar primeiro

| Decisão | Sugestão de partida | Porquê |
|---|---|---|
| Animal e terreno | 40 cabras, 8 ha de olival e mato | Já está no conceito |
| Tarefa | Mantê-las fora de uma zona e mudar a cerca de sítio | Junta contenção e pastoreio |
| Forma de libertar | Marcas no terreno | Dura mais do que no ar |
| Cheiro | Definir as propriedades necessárias e comparar 2 ou 3 candidatos da literatura | Não temos de inventar um químico |
| Locomoção | **Decidido: UGV de quatro rodas motrizes** | Leva mais carga e trabalha mais tempo do que um drone, com menos ruído; as lagartas gastam mais e estragam o solo ao virar |
| Número de robôs | Um | Mantém a dificuldade controlada |

## Quem faz o quê

| Pessoa A: o corpo | Pessoa B: o cérebro |
|---|---|
| Locomoção e cinemática | Sensores e localização |
| Motores, bateria e massa | Modelo do cheiro e do vento |
| Reservatório e doseador | Decisão: onde, quando e que cheiro |
| Desenho do robô e arquitetura | Modelo das cabras e simulação |

**Em conjunto:** requisitos, escolha do cheiro, análise de falhas e revisão final. Cada um revê a parte do outro.

## Fases

Entrega: **terça-feira, 19 de janeiro de 2027**. O objetivo é ter o relatório pronto a 17 e guardar o dia 18 para imprevistos. Só se avança quando a condição estiver cumprida.

| Fase | Datas | O que fazemos | Condição para avançar |
|---|---|---|---|
| 1. Bases | 28 dez a 1 jan | Ler 5 a 8 artigos (cheiro e cabras, cercas virtuais, plumas, patrulha persistente); esboços à mão | O conceito cabe numa frase e num esboço |
| 2. Requisitos | 2 a 4 jan | Fechar as decisões; 8 a 10 requisitos com número, justificação e verificação | Cada número tem fonte ou está marcado como suposição |
| 3. Versão mínima | 5 a 9 jan | Contas da plataforma (A) e simulação simples (B) | Vê-se o robô a pôr cheiro e as cabras a reagir |
| 4. Resultados | 10 a 12 jan | Comparar estratégias, dimensionar componentes, fechar figuras | Há resposta para a pergunta do relatório, mesmo que negativa |
| 5. Escrita | 13 a 15 jan | Primeira versão completa e corte até às 8 páginas | Cabe em 8 páginas |
| 6. Revisão | 16 e 17 jan | Trocar de partes; confirmar contas, fontes e requisitos | Os dois sabem explicar tudo |
| Folga e entrega | 18 e 19 jan | Imprevistos e submissão | |

Cada um vai escrevendo notas da sua parte desde a fase 2, para a escrita não começar do zero.

## Simulação: manter simples

Python, vista de cima, sem Gazebo:
- **Marcas:** a intensidade desce com o tempo; o efeito desce com cada exposição (habituação)
- **Cabras:** pontos que procuram pasto, ficam em grupo e evitam o cheiro, mas não sempre
- **Robô:** vê onde estão as cabras, escolhe o ponto e põe a marca

**Comparar três estratégias:** cerca completa, cheiro só onde as cabras se aproximam, e o mesmo com cheiros alternados.

**Medir:** cabras que passam, maior falha na cerca, distância percorrida e cheiro gasto.

**Se sobrar tempo:** vento, chuva, fome das cabras, deslocar a cerca.

## As 8 páginas

| Secção | Pág. | Quem |
|---|---|---|
| Problema, conceito e requisitos | 1 | Ambos |
| O que já existe e alternativas rejeitadas | 1 | Ambos |
| Plataforma: locomoção, energia, doseador | 2 | A |
| Perceção, localização e arquitetura | 1 | B |
| Modelo do cheiro e decisão do robô | 1,25 | B |
| Simulação e resultados | 1 | B |
| Falhas, segurança e bem-estar animal | 0,5 | A |
| Conclusão | 0,25 | Ambos |

**Figuras essenciais:** conceito, arquitetura, robô com cinemática, mapa da cerca com vento, gráfico das estratégias.

A simulação pesa mais no lado B; quando a plataforma estiver fechada, A ajuda nas experiências e nas figuras.

## Riscos

| Risco | O que fazemos |
|---|---|
| Não há dados de cheiro para cabras | Usar ovelhas ou vacas como referência, assumir e variar o valor |
| Os animais habituam-se | Alternar cheiros e mostrar o limite na simulação |
| O cheiro causa stress ou contamina o solo | Definir como requisito e deixar sempre uma zona livre |
| A simulação cresce demasiado | Parar na versão mínima até o texto estar escrito |

## Começar por aqui

- [x] Páginas: são 8 só de conteúdo, a capa não conta
- [ ] Confirmar com o professor a língua do relatório e se o template pode ser compactado
- [ ] Cada um desenha a sua versão do robô à mão ([esboço base](esbocos/esboco-base.svg))
- [x] Tipo de robô: UGV de quatro rodas; drone e lagartas ficam como alternativas rejeitadas
- [ ] A: definir inclinação máxima, obstáculos e tipo de solo
- [x] Procurar que cheiros afastam cabras e quanto tempo duram ([`cheiros.md`](cheiros.md))
- [ ] B: escolher os sensores para localizar o robô e as cabras
- [ ] Juntos: fechar a tabela de decisões
