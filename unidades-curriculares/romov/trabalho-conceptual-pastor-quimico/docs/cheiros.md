# Cheiros que afastam cabras

Pesquisa de 29 de dezembro de 2026.

**Conclusão:** o extrato de fezes de tigre é o cheiro com melhor evidência em cabras. Atrasou a alimentação junto ao cheiro mais de 5 horas e, num ensaio, repeliu cabras durante 3 dias. O maior problema não é a duração, é a **habituação**: o efeito diminui com o uso repetido.

## O que foi testado

| Cheiro | Testado em cabras? | Resultado | Duração | Leitura |
|---|---|---|---|---|
| Extrato de fezes de tigre | Sim | O melhor de cinco materiais [1] | Mais de 5 h [1]; 3 dias num ensaio [2] | Resumo [1], notícia completa [2] |
| Extrato de fezes de tigre em argila (bentonite) | Sim | Melhor do que sem argila, ao longo de 3 dias [1] | Valor não indicado | Resumo |
| Preparado de larvas (*maggot brew*) | Sim | Também atrasou a alimentação [1] | Mais de 5 h | Resumo |
| Fezes de leão | Sim | As cabras mudaram o local de descanso [3] | Não indicada | Excerto |
| Urina de cão | Sim | Eficácia limitada [1] | Não indicada | Excerto |
| Fezes de dingo | Sim | Não foi eficaz [3] | - | Excerto |
| Pirazinas da urina de lobo (sintéticas) | Não, em veados | Menos aproximações à comida, sinais de medo [4] | Sessões de 15 min | Excerto |
| Gordura de ovelha (Trico) | Não, em veados | Reduziu danos em plantas [5] | 12 semanas de ensaio [5] | Excerto |

"Excerto" quer dizer que só vimos o texto devolvido pela pesquisa. Ler o original antes de citar.

## Opções populares na internet

Blogs e fóruns recomendam outras opções. Comparámos com os estudos que encontrámos:

| Opção | O que encontrámos | Usar? |
|---|---|---|
| Ovo (proteína em decomposição) | Repelente registado que [atua pelo cheiro](https://digitalcommons.unl.edu/cgi/viewcontent.cgi?article=1113&context=gpwdcwp); testado em veados, sem estudo em cabras | **Sim, como candidato alternativo** |
| Urina de lobo | Resultados em veados [4], sem estudo em cabras | Sim, em versão sintética |
| Fezes de cão | Sem estudo; a urina de cão teve eficácia limitada [1] | Não |
| Pimenta-caiena | A capsaicina foi testada em cabras e ficou abaixo do extrato de tigre [1]; atua sobretudo pelo sabor | Não |
| Alho | Já foi dado a cabras [como alimento](https://pmc.ncbi.nlm.nih.gov/articles/PMC12754484/) | Não |
| Alfazema | O óleo é avaliado como [aditivo sensorial para rações](https://efsa.onlinelibrary.wiley.com/doi/10.2903/j.efsa.2024.9017), incluindo de cabras | Não |
| Salva e hortelã-pimenta | Nenhum estudo de repelência encontrado | Não |

Duas ideias a aproveitar, ainda sem dados medidos: a **fome** das cabras reduz o efeito, e a **chuva** obriga a repor o cheiro.

## Habituação

- O efeito diminuiu com o uso repetido, **mesmo com grupos de cabras diferentes** [1].
- Um segundo estudo também encontrou sinais de dessensibilização nas cabras [6]. O cheiro foi mais eficaz quando o tigre tinha comido cabra.

## O que isto muda no projeto

Tínhamos assumido marcas de 60 minutos. Se durarem 5 horas, a conta muda:

| Perímetro de 1130 m, robô a 0,5 m/s, 10 s por marca | Marcas | Tempo por volta |
|---|---|---|
| Marca a cada 10 m | 113 | 57 min |
| Marca a cada 2 m | 565 | 2 h 12 min |
| Marca a cada 1 m | 1130 | 3 h 46 min |

**Um só robô chega, mesmo com marcas a cada metro.** A evaporação deixa de ser o limite. O limite passa a ser a habituação: cada vez que as cabras encontram o cheiro sem perigo real, aprendem a ignorá-lo.

As 5 horas foram medidas num comedouro, com outra comida disponível ao lado. Não foram medidas numa cerca.

## Valores de partida para a simulação

| Parâmetro | Valor base | Variar entre | Origem |
|---|---|---|---|
| Duração da marca | 5 h | 1 h e 72 h | [1], [2] |
| Alcance do cheiro | 2 m | 0,5 e 10 m | **Suposição**, nenhuma fonte lida o indica |
| Perda de efeito por exposição | 10% | 0 e 30% | **Suposição**, só se sabe que existe |
| Efeito do vento e da chuva | A definir | - | **Sem dados encontrados** |

## Escolha proposta

- **Cheiro principal:** versão sintética inspirada no extrato de tigre. A notícia da universidade fala em ácidos gordos e compostos de enxofre [2]. Usar fezes reais não é prático.
- **Cheiro alternado:** pirazinas sintéticas, como hipótese. Não encontrámos testes em cabras.
- **Suporte:** grânulos de argila, para libertação lenta. É também simples de dosear por um robô.

## Bem-estar

O cheiro funciona por medo de predadores. Precisamos de limitar a exposição e deixar sempre uma zona sem cheiro, com água e comida. As regras de uso e o que se sabe do stress estão em [segurança e bem-estar](seguranca.md).

## O que falta

- [ ] Ler [1] e [3] completos (acesso pela biblioteca do ISEP): dose, distância e número de cabras
- [ ] Procurar dados de alcance e de efeito da chuva
- [ ] Procurar em que exposição começa a habituação

## Fontes

1. Murray, Burns e Davy (2006), [Development of an animal repellent](https://publish.csiro.au/an/ea06004), *Aust. J. Exp. Agric.* 46(7), 851-856
2. Universidade de Queensland (2006), [Tiger poo shoos pests](https://news.uq.edu.au/2006-02-16-tiger-poo-shoos-pests), notícia
3. Cox et al. (2012), [Manipulating resource use by goats with predator fecal odors](https://wildlife.onlinelibrary.wiley.com/doi/10.1002/wsb.215), *Wildlife Society Bulletin*
4. Osada et al. (2014), [Pyrazine analogs are active components of wolf urine](https://pmc.ncbi.nlm.nih.gov/articles/PMC4132518/), *Front. Behav. Neurosci.*
5. Curtis e Eshenaur (2022), [ensaio de inverno com Trico](https://digitalcommons.usu.edu/hwi/vol16/iss1/6)
6. Cox et al. (2010), [Pest responses to odors from predators](https://rune.une.edu.au/web/handle/1959.11/8742), *J. Wildl. Manage.* 74(8), 1737-1744
