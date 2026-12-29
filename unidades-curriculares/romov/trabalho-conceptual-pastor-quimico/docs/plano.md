# Pastor Químico: plano de trabalho

## A ideia central

**Um robô que contém o rebanho com cercas de cheiro.** Lança pequenas marcas para o terreno e decide onde, quando e que cheiro usar, conforme a posição das cabras.

**Pergunta do relatório (provisória):** *como conter o rebanho com o mínimo de cheiro, antes que as cabras deixem de lhe ligar?*

Porquê marcas e não libertar cheiro para o ar: uma nuvem desaparece em segundos com vento, enquanto uma marca continua a emitir. A base sobre cheiros, duração e habituação está em [`cheiros.md`](cheiros.md).

## Onde estamos (29 de dezembro de 2026)

As fases 1 a 4 estão adiantadas: já há requisitos, robô, contas e simulação. **Não entram mais funcionalidades nem simulações.**

**Falta:**
- [ ] Escolher como o lançador se corrige quando a bola não se vê na erva ([opções](lancador/lancador.md))
- [ ] O Pedro validar as decisões
- [ ] Decidir quem é a pessoa A e a pessoa B
- [ ] Ler completos os artigos marcados como "resumo" ou "excerto" antes de os citar
- [ ] Confirmar com o professor a língua, se o template pode ser compactado e se as referências contam nas 8 páginas
- [ ] Aprovar a estrutura das 8 páginas e escrever

## Decisões tomadas

| Decisão | Escolha |
|---|---|
| Animal e terreno | 40 cabras, 8 ha de olival e mato |
| Tarefa | Manter as cabras dentro de uma linha. Mudar a cerca de sítio fica de fora |
| Forma de libertar | Bolas de argila de 5 g, lançadas de 2 a 5 m |
| Cheiro | Dois, alternados: um inspirado no de tigre e um segundo, por testar em cabras |
| Robô | Um UGV de quatro rodas motrizes, que vira como um tanque; drone e lagartas rejeitados |
| Comportamento | Faz a cerca base e depois acompanha a cabra mais próxima da linha |
| Lançador | Duas rodas a girar, cano fixo a 45°; o robô para para lançar |
| Debaixo das oliveiras | Fica na clareira, com GNSS, e lança para lá |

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

## Simulação

Está feita e fechada. Resultados e limites no [README da simulação](../simulacao/README.md).

## As 8 páginas

Distribuição inicial. **Vai ser revista:** a nova estrutura espera aprovação.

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
| O cheiro causa stress ou contamina o solo | Zona livre (R10) e regras de uso ([segurança](seguranca.md)) |
| Aparecerem mais ideias a meio da escrita | Ficam como trabalho futuro |
