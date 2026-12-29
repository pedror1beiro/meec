# Pastor Químico

Projeto conceptual de um robô para o pastoreio de animais, da unidade curricular de Robótica Móvel.

O robô contém um rebanho de cabras sem coleiras nem vedação: lança bolas de argila com cheiro para uma linha no terreno e reforça-as à frente da cabra que se aproxima.

**Pergunta do trabalho (provisória):** como conter o rebanho com o mínimo de cheiro, antes que as cabras deixem de lhe ligar?

![Versão 1](docs/esbocos/esboco-v1.svg)

- **Entrega:** 19 de janeiro de 2027, relatório técnico com o máximo de 8 páginas
- **Estado (29 de dezembro de 2026):** parte técnica fechada; primeira versão do relatório escrita, por rever pelo grupo

**Resultado principal, em simulação:** com quase o mesmo cheiro, reforçar à frente das cabras evita 32 ± 4 passagens por dia face a renovar a cerca por igual. Mesmo assim, passam 44% das tentativas. O comportamento das cabras é suposto.

| Documento | O que tem |
|---|---|
| [Plano](docs/plano.md) | Fases, divisão do trabalho e o que falta |
| [O que já existe](docs/estado-da-arte.md) | Soluções parecidas e o que a nossa tem de diferente |
| [Cheiros](docs/cheiros.md) | O que afasta cabras, com fontes |
| [Requisitos e robô](docs/esbocos/opcoes.md) | Requisitos, três opções e a versão escolhida |
| [Movimento e localização](docs/movimento/movimento.md) | Cinemática, seguimento da linha e EKF |
| [Lançador](docs/lancador/lancador.md) | Mecanismo, cálculo do tiro e correção |
| [Arquitetura](docs/arquitetura/arquitetura.md) | Blocos, estados e falhas |
| [Segurança e bem-estar](docs/seguranca.md) | Riscos e uso de um cheiro que funciona por medo |
| [Simulação](simulacao/README.md) | Como correr, resultados e limites |
| [Relatório](relatorio/Pastor_Quimico.pdf) | Primeira versão, em 8 páginas. Fonte em `relatorio/Pastor_Quimico.tex` |
