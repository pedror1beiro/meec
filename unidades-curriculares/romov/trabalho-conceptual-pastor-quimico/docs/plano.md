# Pastor Químico: plano de trabalho

## A ideia central (proposta)

**Uma cerca de cheiro que se evapora, e um robô que a mantém viva.**

O robô deposita pequenas marcas de cheiro no terreno. Cada marca enfraquece com o tempo, o vento e a chuva. O robô tem de decidir **que marca renovar a seguir**, antes que se abra uma falha por onde as cabras passem.

**Pergunta do relatório:** *quantos metros de cerca de cheiro consegue um só robô manter, e como muda isso com o vento?*

Porquê marcas e não libertar cheiro para o ar: uma nuvem desaparece em segundos com vento, enquanto uma marca continua a emitir. A renovação das marcas passa a ser um problema de robótica móvel.

### Primeira conta
- Marcas a cada 10 m, robô a 0,5 m/s, 10 s por marca: 30 s por marca
- Se cada marca durar 60 min, o robô mantém 120 marcas, ou seja **1200 m**
- Um terreno quadrado de 8 ha tem cerca de 1130 m de perímetro: **dá, mas à justa**
- Com marcas a cada 5 m, só mantém 900 m: **já não dá**

A duração de 60 min é uma suposição. É o número mais importante do projeto, e a simulação deve mostrar o que acontece quando muda.

## Decisões a fechar primeiro

| Decisão | Sugestão de partida | Porquê |
|---|---|---|
| Animal e terreno | 40 cabras, 8 ha de olival e mato | Já está no conceito |
| Tarefa | Mantê-las fora de uma zona e mudar a cerca de sítio | Junta contenção e pastoreio |
| Forma de libertar | Marcas no terreno | Dura mais do que no ar |
| Cheiro | Definir as propriedades necessárias e comparar 2 ou 3 candidatos da literatura | Não temos de inventar um químico |
| Locomoção | Comparar rodas 4×4 e lagartas | As lagartas podem ser desnecessárias |
| Número de robôs | Um | Mantém a dificuldade controlada |

## Quem faz o quê

| Pessoa A: o corpo | Pessoa B: o cérebro |
|---|---|
| Locomoção e cinemática | Sensores e localização |
| Motores, bateria e massa | Modelo do cheiro e do vento |
| Reservatório e doseador | Escolha da próxima marca |
| Desenho do robô e arquitetura | Modelo das cabras e simulação |

**Em conjunto:** requisitos, escolha do cheiro, análise de falhas e revisão final. Cada um revê a parte do outro.

## Fases

Entrega: **terça-feira, 19 de janeiro de 2027**. O objetivo é ter o relatório pronto a 17 e guardar o dia 18 para imprevistos. Só se avança quando a condição estiver cumprida.

| Fase | Datas | O que fazemos | Condição para avançar |
|---|---|---|---|
| 1. Bases | 28 dez a 1 jan | Ler 5 a 8 artigos (cheiro e cabras, cercas virtuais, plumas, patrulha persistente); esboços à mão | O conceito cabe numa frase e num esboço |
| 2. Requisitos | 2 a 4 jan | Fechar as decisões; 8 a 10 requisitos com número, justificação e verificação | Cada número tem fonte ou está marcado como suposição |
| 3. Versão mínima | 5 a 9 jan | Contas da plataforma (A) e simulação simples (B) | Vê-se uma cerca a enfraquecer e um robô a renová-la |
| 4. Resultados | 10 a 12 jan | Comparar estratégias, dimensionar componentes, fechar figuras | Há resposta para a pergunta do relatório, mesmo que negativa |
| 5. Escrita | 13 a 15 jan | Primeira versão completa e corte até às 8 páginas | Cabe em 8 páginas |
| 6. Revisão | 16 e 17 jan | Trocar de partes; confirmar contas, fontes e requisitos | Os dois sabem explicar tudo |
| Folga e entrega | 18 e 19 jan | Imprevistos e submissão | |

Cada um vai escrevendo notas da sua parte desde a fase 2, para a escrita não começar do zero.

## Simulação: manter simples

Python, vista de cima, sem Gazebo:
- **Marcas:** a intensidade desce com o tempo; o vento desloca a zona de efeito
- **Cabras:** pontos que procuram pasto, ficam em grupo e evitam o cheiro, mas não sempre
- **Robô:** anda até à marca escolhida e renova-a

**Comparar três estratégias:** volta fixa, renovar a marca mais fraca, e renovar a que tem maior risco (fraca, com vento desfavorável e cabras perto).

**Medir:** cabras que passam, maior falha na cerca, distância percorrida e cheiro gasto.

**Se sobrar tempo:** chuva, habituação das cabras, deslocar a cerca.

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

- [ ] Confirmar com o professor: língua do relatório e se capa e referências contam nas 8 páginas
- [ ] Cada um desenha o robô à mão, em separado
- [ ] A: comparar rodas e lagartas para o terreno
- [ ] B: procurar que cheiros afastam cabras e quanto tempo duram
- [ ] Juntos: fechar a tabela de decisões
